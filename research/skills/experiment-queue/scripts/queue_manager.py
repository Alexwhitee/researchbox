#!/usr/bin/env python3
"""queue_manager.py: scheduler for multi-seed / multi-config experiment queues.

Runs on the host that owns the GPUs (a Linux box reached over SSH, or the local
machine). Reads a manifest, launches jobs across free GPUs inside `screen`
sessions, retries on CUDA OOM, cleans stale screens, enforces phase dependencies
and writes its state to disk after every step.

Usage on the GPU host:
    nohup python3 queue_manager.py \\
        --manifest manifest.json \\
        --state queue_state.json \\
        --log-dir ./logs \\
        > queue_mgr.log 2>&1 &

Check a manifest first, without launching anything:
    python3 queue_manager.py --manifest manifest.json --dry-run

Pass --log-dir, not --log: --log is accepted for compatibility but unused.
Per-job log files in --log-dir drive OOM detection and stale-screen cleanup.

State file (queue_state.json):
{
  "meta": {"project": "...", "started": "ISO8601", "manifest_path": "..."},
  "phases": [{"name": "...", "depends_on": [...], "status": "pending|running|completed"}],
  "jobs": [
    {"id": "...", "phase": "...", "cmd": "...", "expected_output": "...",
     "status": "pending|running|completed|failed_oom|failed_other|stuck",
     "gpu": 3, "screen_name": "EQ_...", "pid": 12345, "attempts": 1,
     "started": "...", "completed": null, "error": null}
  ]
}

Every job needs `expected_output`: completion is decided by that file (glob
allowed) existing, never by the screen state alone. A job without it can only
end as `stuck`, so validation rejects it.

Manifest commands run verbatim in a shell on this host. Review the manifest
before launching it.
"""

import argparse
import glob
import json
import math
import os
import re
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


OOM_RE = re.compile(r"(CUDA out of memory|torch\.OutOfMemoryError)")
DEFAULT_GPU_FREE_THRESHOLD_MIB = 500
POLL_INTERVAL_SEC = 60
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")
SAFE_ENV_RE = re.compile(r"^[A-Za-z0-9_.\-/]+$")
PLACEHOLDER_RE = re.compile(r"\$\{([^}]+)\}")
TERMINAL = ("completed", "stuck")


def resolve_conda_hook(manifest_hook=None):
    """Resolve the conda hook command: manifest, env var, auto-detect, PATH.

    manifest_hook: the manifest's `conda_hook` value, either a full
        `eval "$(/path/conda shell.bash hook)"` string or a bare conda binary
        path (wrapped automatically). The environment variable CONDA_HOOK is the
        second choice (ARIS_CONDA_HOOK is still read for older setups).
    """
    def wrap(path_or_cmd):
        if path_or_cmd.startswith("eval"):
            return path_or_cmd
        return f'eval "$({path_or_cmd} shell.bash hook)"'

    if manifest_hook:
        return wrap(manifest_hook)
    env_hook = os.environ.get("CONDA_HOOK") or os.environ.get("ARIS_CONDA_HOOK")
    if env_hook:
        return wrap(env_hook)
    for p in (
        os.path.expanduser("~/anaconda3/bin/conda"),
        os.path.expanduser("~/miniconda3/bin/conda"),
        os.path.expanduser("~/miniforge3/bin/conda"),
        "/opt/anaconda3/bin/conda",
        "/opt/miniconda3/bin/conda",
        "/opt/miniforge3/bin/conda",
        "/usr/local/anaconda3/bin/conda",
        "/opt/homebrew/anaconda3/bin/conda",
    ):
        if os.path.exists(p):
            return wrap(p)
    out, rc = run("command -v conda 2>/dev/null")
    if rc == 0 and out.strip():
        return wrap(out.strip())
    return 'eval "$(conda shell.bash hook)"'


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def parse_ts(value):
    return datetime.fromisoformat(value.rstrip("Z")).replace(tzinfo=timezone.utc)


def run(cmd, check=False, capture=True):
    """Run a shell command, return (stdout, returncode)."""
    r = subprocess.run(cmd, shell=True, capture_output=capture, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{r.stderr}")
    return r.stdout, r.returncode


def gpu_memory_used():
    """Return a list of used MiB per GPU index."""
    out, rc = run("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")
    if rc != 0:
        return []
    return [int(x.strip()) for x in out.strip().split("\n") if x.strip()]


def free_gpus(allowed, threshold_mib=DEFAULT_GPU_FREE_THRESHOLD_MIB):
    """Return GPU indices whose memory.used is below the threshold."""
    used = gpu_memory_used()
    return [i for i in allowed if i < len(used) and used[i] < threshold_mib]


def screen_exists(name):
    out, _ = run("screen -ls")
    return re.search(rf"^\s*\d+\.{re.escape(name)}\s", out, re.MULTILINE) is not None


def kill_screen(name):
    run(f"screen -S {shlex.quote(name)} -X quit", check=False)


def detect_oom_in_log(log_path):
    if not log_path or not Path(log_path).exists():
        return False
    try:
        out, _ = run(f"tail -c 10000 {shlex.quote(log_path)}")
        return bool(OOM_RE.search(out))
    except Exception:
        return False


def output_exists(path_pattern, cwd):
    """Check whether the expected output exists (shell glob allowed)."""
    if not path_pattern:
        return False
    full = os.path.join(cwd, path_pattern) if not os.path.isabs(path_pattern) else path_pattern
    return bool(glob.glob(full))


def _normalize_depends_on(value):
    """A bare string used to be the documented shape; iterating it per character
    would keep the phase from ever becoming ready."""
    return [value] if isinstance(value, str) else (value or [])


def validate_manifest(manifest):
    """Return (errors, warnings) for a manifest dict. Errors must stop the launch."""
    errors, warnings = [], []
    phases = manifest.get("phases")
    if not isinstance(phases, list) or not phases:
        return ["manifest has no `phases` list (run build_manifest.py or write phases by hand)"], warnings
    names = [p.get("name") for p in phases]
    for n in set(names):
        if names.count(n) > 1:
            errors.append(f"duplicate phase name: {n!r}")
    seen_ids = {}
    env = manifest.get("conda", "base")
    if not isinstance(env, str) or not SAFE_ENV_RE.match(env):
        errors.append(f"conda env name {env!r} has characters outside [A-Za-z0-9_./-]")
    gpus = manifest.get("gpus", list(range(8)))
    if not isinstance(gpus, list) or not gpus or not all(type(g) is int and g >= 0 for g in gpus) or len(set(gpus)) != len(gpus):
        errors.append("`gpus` must be a non-empty list of non-negative integers")
    mp = manifest.get("max_parallel", len(gpus) if gpus else 0)
    if type(mp) is not int or mp < 1:
        errors.append("`max_parallel` must be a positive integer")
    if type(manifest.get("strict", False)) is not bool:
        errors.append("strict must be a boolean")
    if manifest.get("strict") and (type(manifest.get("deadline_epoch")) is not int
                                   or not isinstance(manifest.get("stop_file"), str) or not manifest["stop_file"].strip()):
        errors.append("strict queues require an integer deadline_epoch and a stop_file")
    if "pause_file" in manifest and (not isinstance(manifest["pause_file"], str) or not manifest["pause_file"].strip()):
        errors.append("pause_file must be a path")
    for p in phases:
        pname = p.get("name")
        jobs = p.get("jobs", [])
        if not pname:
            errors.append("a phase has no name")
        if not jobs:
            errors.append(f"phase {pname!r} has no jobs; it can never complete and would block its dependents")
        for dep in _normalize_depends_on(p.get("depends_on")):
            if dep not in names:
                errors.append(f"phase {pname!r} depends on unknown phase {dep!r}")
        for j in jobs:
            jid = j.get("id")
            if not isinstance(jid, str) or not SAFE_ID_RE.match(jid):
                errors.append(f"job id {jid!r} in phase {pname!r} must match [A-Za-z0-9][A-Za-z0-9_.-]* (it names a screen session)")
                continue
            if jid in seen_ids:
                errors.append(f"duplicate job id {jid!r} (phases {seen_ids[jid]!r} and {pname!r})")
            seen_ids[jid] = pname
            if not j.get("cmd"):
                errors.append(f"job {jid!r} has no cmd")
            if not j.get("expected_output"):
                errors.append(f"job {jid!r} has no expected_output; completion cannot be detected and the job would end `stuck`")
            for field in ("cmd", "expected_output"):
                for ph in PLACEHOLDER_RE.findall(str(j.get(field, ""))):
                    if not (field == "cmd" and ph == "GPU"):
                        errors.append(f"job {jid!r}: unresolved placeholder ${{{ph}}} in {field}")
    # dependency cycles
    deps = {p.get("name"): _normalize_depends_on(p.get("depends_on")) for p in phases}
    state = {}

    def visit(n, trail):
        if state.get(n) == 2:
            return
        if state.get(n) == 1:
            errors.append("phase dependency cycle: " + " -> ".join(trail + [n]))
            return
        state[n] = 1
        for d in deps.get(n, []):
            if d in deps:
                visit(d, trail + [n])
        state[n] = 2

    for n in deps:
        visit(n, [])
    if not manifest.get("cwd"):
        warnings.append("manifest has no `cwd`; jobs will run in the scheduler's working directory")
    return errors, warnings


def dry_run_report(manifest):
    """Print the launch plan: phases in dependency order, job counts, rough wave count."""
    errors, warnings = validate_manifest(manifest)
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        return 1
    gpus = manifest.get("gpus", list(range(8)))
    mp = min(manifest.get("max_parallel", len(gpus)), len(gpus))
    phases = {p["name"]: p for p in manifest["phases"]}
    deps = {n: _normalize_depends_on(p.get("depends_on")) for n, p in phases.items()}
    done, order = set(), []
    while len(done) < len(phases):
        ready = [n for n in phases if n not in done and all(d in done for d in deps[n])]
        order.extend(ready)
        done.update(ready)
    total = 0
    print(f"project={manifest.get('project', 'unknown')} gpus={gpus} max_parallel={mp}")
    for n in order:
        jobs = phases[n].get("jobs", [])
        total += len(jobs)
        waves = math.ceil(len(jobs) / mp)
        print(f"phase {n}: {len(jobs)} jobs, ~{waves} wave(s), depends_on={deps[n] or '-'}")
        for j in jobs[:3]:
            print(f"    {j['id']}: {j['cmd'][:110]}")
        if len(jobs) > 3:
            print(f"    ... {len(jobs) - 3} more")
    print(f"total jobs: {total}. Nothing was launched (dry run).")
    return 0


def load_state(state_file, manifest):
    """Load state from disk or initialise it from the manifest."""
    if Path(state_file).exists():
        with open(state_file, encoding="utf-8") as f:
            state = json.load(f)
        for phase in state.get("phases", []):
            phase["depends_on"] = _normalize_depends_on(phase.get("depends_on"))
        return state
    return {
        "meta": {
            "project": manifest.get("project", "unknown"),
            "started": now(),
            "manifest_path": str(manifest.get("_path", "")),
        },
        "phases": [
            {"name": p.get("name", f"phase_{i}"),
             "depends_on": _normalize_depends_on(p.get("depends_on")),
             "status": "pending"}
            for i, p in enumerate(manifest.get("phases", []))
        ],
        "jobs": [],
    }


def save_state(state, state_file):
    tmp = state_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, state_file)


def phase_ready(phase_name, state):
    """True when every phase in depends_on has status `completed`."""
    for p in state["phases"]:
        if p["name"] == phase_name:
            for dep in p["depends_on"]:
                dep_phase = next((x for x in state["phases"] if x["name"] == dep), None)
                if not dep_phase or dep_phase["status"] != "completed":
                    return False
            return True
    return False


def phase_complete(phase_name, state):
    phase_jobs = [j for j in state["jobs"] if j.get("phase") == phase_name]
    if not phase_jobs:
        return False
    return all(j["status"] in TERMINAL for j in phase_jobs)


def assign_jobs_to_phases(manifest, state):
    """Make sure state.jobs holds every manifest job; idempotent."""
    for phase in manifest.get("phases", []):
        phase_name = phase.get("name")
        for job in phase.get("jobs", []):
            if not any(j["id"] == job["id"] for j in state["jobs"]):
                state["jobs"].append({
                    "id": job["id"],
                    "phase": phase_name,
                    "cmd": job["cmd"],
                    "expected_output": job.get("expected_output"),
                    "status": "pending",
                    "gpu": None,
                    "screen_name": None,
                    "pid": None,
                    "attempts": 0,
                    "started": None,
                    "completed": None,
                    "error": None,
                })


def launch_job(job, gpu, conda_env, cwd, log_dir, conda_hook):
    """Launch a job in a detached screen; return (screen_name, pid)."""
    screen_name = f"EQ_{job['id']}"
    if screen_exists(screen_name):
        kill_screen(screen_name)
        time.sleep(2)
    log_file = os.path.join(log_dir, f"{job['id']}.log")
    cmd_with_gpu = job["cmd"].replace("${GPU}", str(gpu))
    full = (
        f'cd {shlex.quote(cwd)} && '
        f'{conda_hook} && '
        f'conda activate {shlex.quote(conda_env)} && '
        f'CUDA_VISIBLE_DEVICES={gpu} {cmd_with_gpu} 2>&1 | tee {shlex.quote(log_file)}'
    )
    run(f'screen -dmS {shlex.quote(screen_name)} bash -c {shlex.quote(full)}')
    time.sleep(2)
    pid_out, _ = run(
        f"ps -ef | grep 'CUDA_VISIBLE_DEVICES={gpu} ' | grep -v grep | "
        f"grep python | awk '{{print $2}}' | head -1")
    pid = pid_out.strip()
    return screen_name, (int(pid) if pid.isdigit() else None)


def exit_receipt(job, log_dir):
    return Path(log_dir) / f"{job['id']}.exit"


def launch_strict_job(job, gpu, conda_env, cwd, log_dir, conda_hook):
    receipt = exit_receipt(job, log_dir)
    log = shlex.quote(str(Path(log_dir) / f"{job['id']}.log"))
    command = job["cmd"].replace("${GPU}", str(gpu))
    full = (f"( cd {shlex.quote(cwd)} && {conda_hook} && conda activate {shlex.quote(conda_env)} && "
            f"export CUDA_VISIBLE_DEVICES={gpu} && {command} ) > {log} 2>&1; "
            f"printf '%s\\n' \"$?\" > {shlex.quote(str(receipt) + '.tmp')} && "
            f"mv {shlex.quote(str(receipt) + '.tmp')} {shlex.quote(str(receipt))}")
    _, rc = run(f"screen -dmS {shlex.quote(job['screen_name'])} bash -c {shlex.quote(full)}")
    if rc:
        raise RuntimeError("could not start strict screen session")


def strict_job_status(job, log_dir, cwd):
    if screen_exists(job["screen_name"]):
        return "running", None
    receipt = exit_receipt(job, log_dir)
    if receipt.is_file() and receipt.read_text(encoding="utf-8").strip() == "0":
        if (Path(cwd) / job["expected_output"]).is_file():
            return "completed", None
    return "stuck", "no successful exit and fresh output for this job"


def job_status_check(job, log_dir, cwd):
    """Return (new_status, error) for a running job."""
    screen_name = job["screen_name"]
    log_file = os.path.join(log_dir, f"{job['id']}.log")

    if job.get("expected_output") and output_exists(job["expected_output"], cwd):
        return "completed", None
    if detect_oom_in_log(log_file):
        return "failed_oom", "CUDA OOM detected"
    if screen_name and screen_exists(screen_name):
        if job.get("pid"):
            _, rc = run(f"kill -0 {job['pid']} 2>/dev/null")
            if rc == 0:
                return "running", None
            return "failed_other", "Process exited without expected output (stale screen)"
        return "running", None
    return "failed_other", "Screen exited without expected output"


def pending_jobs_in_active_phases(state, manifest):
    active = [
        p.get("name") for p in manifest.get("phases", [])
        if phase_ready(p.get("name"), state) and not phase_complete(p.get("name"), state)
    ]
    return [j for j in state["jobs"] if j["status"] == "pending" and j["phase"] in active]


def step(manifest, state, state_file, log_dir):
    """One scheduler step: poll running jobs, requeue or park failures, launch, save."""
    cwd = manifest.get("cwd", ".")
    conda_env = manifest.get("conda", "base")
    conda_hook = resolve_conda_hook(manifest.get("conda_hook"))
    allowed_gpus = manifest.get("gpus", list(range(8)))
    max_parallel = manifest.get("max_parallel", len(allowed_gpus))
    gpu_free_threshold = manifest.get("gpu_free_threshold_mib", DEFAULT_GPU_FREE_THRESHOLD_MIB)
    oom_delay = manifest.get("oom_retry", {}).get("delay", 120)
    max_oom_attempts = manifest.get("oom_retry", {}).get("max_attempts", 3)
    strict = manifest.get("strict", False)
    stopped = strict and (Path(manifest["stop_file"]).exists() or time.time() >= manifest["deadline_epoch"])
    paused = strict and manifest.get("pause_file") and Path(manifest["pause_file"]).exists()

    # 1. poll running jobs
    for job in state["jobs"]:
        if job["status"] != "running":
            continue
        checker = strict_job_status if strict else job_status_check
        new_status, err = checker(job, log_dir, cwd)
        if new_status == "running":
            continue
        job["status"] = new_status
        job["error"] = err
        job["completed"] = now()
        if not strict and job["screen_name"]:
            kill_screen(job["screen_name"])

    # 2. park non-OOM failures; requeue OOM failures after the delay
    for job in state["jobs"]:
        if job["status"] == "failed_other":
            job["status"] = "stuck"
            continue
        if job["status"] != "failed_oom":
            continue
        if strict or job["attempts"] >= max_oom_attempts:
            job["status"] = "stuck"
            continue
        if job["completed"]:
            elapsed = (datetime.now(timezone.utc) - parse_ts(job["completed"])).total_seconds()
            if elapsed >= oom_delay:
                job["status"] = "pending"

    # 3. launch new jobs, never two on one GPU
    if strict:
        failed_phases = {p["name"] for p in state["phases"] if p["status"] == "failed"}
        blocked_phases = {p["name"] for p in state["phases"] if failed_phases.intersection(p["depends_on"])}
        for job in state["jobs"]:
            if job["status"] == "pending" and (stopped or job["phase"] in blocked_phases):
                job.update(status="stuck", error="stop/deadline" if stopped else "dependency failed")
    running = [j for j in state["jobs"] if j["status"] == "running"]
    pending = [] if paused else pending_jobs_in_active_phases(state, manifest)
    taken = {j["gpu"] for j in running if j.get("gpu") is not None}
    free = [g for g in free_gpus(allowed_gpus, gpu_free_threshold) if g not in taken]
    slots = min(max_parallel - len(running), len(free), len(pending))
    for i in range(max(slots, 0)):
        job, gpu = pending[i], free[i]
        if strict:
            if Path(manifest["stop_file"]).exists() or time.time() >= manifest["deadline_epoch"]:
                break
            name = f"EQ_{job['id']}"
            if (Path(cwd) / job["expected_output"]).exists() or exit_receipt(job, log_dir).exists() or screen_exists(name):
                job.update(status="stuck", error="existing output, exit receipt or screen")
                continue
            job.update(status="running", gpu=gpu, screen_name=name, attempts=1, started=now(), error=None)
            save_state(state, state_file)
            launch_strict_job(job, gpu, conda_env, cwd, log_dir, conda_hook)
            continue
        screen_name, pid = launch_job(job, gpu, conda_env, cwd, log_dir, conda_hook)
        job.update(status="running", gpu=gpu, screen_name=screen_name, pid=pid,
                   attempts=job["attempts"] + 1, started=now(), error=None)

    # 4. phase status
    for phase in state["phases"]:
        if phase_complete(phase["name"], state):
            failed = strict and any(j["phase"] == phase["name"] and j["status"] != "completed" for j in state["jobs"])
            phase["status"] = "failed" if failed else "completed"
        elif any(j["status"] == "running" for j in state["jobs"] if j.get("phase") == phase["name"]):
            phase["status"] = "running"

    save_state(state, state_file)


def all_done(state):
    return all(j["status"] in TERMINAL for j in state["jobs"])


def run_queue(args, manifest, log_dir):
    state = load_state(args.state, manifest)
    if manifest.get("strict"):
        from hashlib import sha256
        fingerprint = sha256(Path(args.manifest).read_bytes()).hexdigest()
        if Path(args.state).exists() and state["meta"].get("manifest_sha256") != fingerprint:
            raise ValueError("strict queue manifest changed")
        if Path(args.state).exists():
            frozen = {j["id"]: (p["name"], j["cmd"], j.get("expected_output"))
                      for p in manifest["phases"] for j in p["jobs"]}
            saved = {j["id"]: (j["phase"], j["cmd"], j["expected_output"]) for j in state["jobs"]}
            if frozen != saved or len(saved) != len(state["jobs"]):
                raise ValueError("strict queue state differs from manifest")
            expected = [(p["name"], _normalize_depends_on(p.get("depends_on"))) for p in manifest["phases"]]
            if [(p["name"], p["depends_on"]) for p in state["phases"]] != expected:
                raise ValueError("strict queue dependencies changed")
            for job in state["jobs"]:
                if job["status"] == "completed" and strict_job_status(job, log_dir, manifest["cwd"])[0] != "completed":
                    raise ValueError("completed job lacks matching success receipt")
        state["meta"]["manifest_sha256"] = fingerprint
    assign_jobs_to_phases(manifest, state)
    save_state(state, args.state)

    print(f"[{now()}] Queue manager started with {len(state['jobs'])} jobs", flush=True)
    while not all_done(state):
        try:
            step(manifest, state, args.state, log_dir)
        except Exception as e:
            if manifest.get("strict"):
                raise
            print(f"[{now()}] Step error: {e}", flush=True)
        if not all_done(state):
            time.sleep(args.poll)
    print(f"[{now()}] All jobs done")
    return int(bool(manifest.get("strict") and any(j["status"] != "completed" for j in state["jobs"])))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--state", help="state file (required unless --dry-run)")
    ap.add_argument("--log", default=None, help="accepted for compatibility; unused")
    ap.add_argument("--log-dir", default=None, help="per-job log directory (default: manifest cwd)")
    ap.add_argument("--poll", type=int, default=POLL_INTERVAL_SEC, help="seconds between steps")
    ap.add_argument("--dry-run", action="store_true", help="validate the manifest and print the plan; launch nothing")
    args = ap.parse_args(argv)

    with open(args.manifest, encoding="utf-8") as f:
        manifest = json.load(f)
    manifest["_path"] = args.manifest

    if args.dry_run:
        return dry_run_report(manifest)
    paths = (Path.cwd(), args.manifest, args.state, manifest.get("cwd"))
    if any((base / ".researchbox").exists() for item in paths if item
           for base in (Path(item).resolve(), *Path(item).resolve().parents)):
        raise SystemExit("Managed project: use experiment-pipeline workflow.py status / dispatch")
    if not args.state:
        ap.error("--state is required unless --dry-run")

    errors, warnings = validate_manifest(manifest)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        print("Manifest rejected; nothing was launched.")
        return 1

    log_dir = args.log_dir or manifest.get("cwd", ".")
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    if not manifest.get("strict"):
        return run_queue(args, manifest, log_dir)
    import fcntl
    with open(args.state + ".lock", "a", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return run_queue(args, manifest, log_dir)
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"Strict queue paused: {exc}", file=sys.stderr)
            return 2


if __name__ == "__main__":
    sys.exit(main())
