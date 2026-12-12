#!/usr/bin/env python3
"""Run a bounded, explicitly approved sequence of validation probes."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

SCRIPT = Path(__file__).resolve()
sys.path.insert(0, str(SCRIPT.parent / "shared" / "scripts"))
from runtime_runner import atomic_write_json

SKILLS = SCRIPT.parents[2]
RUNNER = SKILLS / "experiment-run/scripts/run_manifest.py"
QUEUE = SKILLS / "experiment-queue/scripts/queue_manager.py"
LABEL = "PRELIMINARY_NON_PAPER"
GRACE_SECONDS = 30


class CampaignError(ValueError):
    pass


class ScopeChanged(CampaignError):
    pass


def require(condition, message):
    if not condition:
        raise CampaignError(message)


def read(path):
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    require(isinstance(value, dict), f"expected a JSON object in {path}")
    return value


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def file_id(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return {"path": str(path), "sha256": h.hexdigest()}


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)
    require(result.returncode == 0, "git could not verify the approved repository or revision")
    return result.stdout.strip()


def verify_checkout(repo, commit):
    require(git(repo, "rev-parse", "HEAD") == commit, "workspace HEAD differs from the approved commit")
    require(not git(repo, "status", "--porcelain", "--untracked-files=all"), "workspace has uncommitted or untracked files")


def verify_inputs(plan):
    try:
        require(socket.gethostname() == plan["target"]["host"], "running on a different host than approved")
        verify_checkout(Path(plan["repo"]), plan["commit"])
        for record in (plan["evaluator"], plan["validation"], plan["baseline"]):
            require(file_id(Path(record["path"])) == record, "approved evaluator, validation data or baseline changed")
    except (OSError, CampaignError) as exc:
        raise ScopeChanged(str(exc)) from exc


def positive_seconds(hours):
    require(type(hours) in {int, float} and math.isfinite(hours) and hours * 3600 >= 1,
            "budget hours must provide at least one finite second")
    return int(hours * 3600)


def metric_value(data, evaluation, dataset):
    require(data.get("split") == evaluation["split"] and data.get("dataset") == dataset,
            "metrics dataset or split differs from the authorized validation evaluation")
    score = data.get(evaluation["primary_metric"])
    require(type(score) in {int, float} and math.isfinite(score), "primary metric is missing or invalid")
    return score


def build_plan(config_path, repo, output):
    campaign = read(config_path)
    settings, spec = campaign["unattended"], campaign["variant_spec"]
    eval_spec = campaign["evaluation_source"]
    budget = campaign["compute_budget"]
    require(all(isinstance(section, dict) for section in (settings, spec, eval_spec, budget)),
            "unattended, variant_spec, evaluation_source and compute_budget must be JSON objects")
    require(isinstance(campaign["current_research"], str), "current_research must name a Git commit")
    anchor = campaign["current_research"].rsplit("@", 1)[-1]
    require(re.fullmatch(r"[a-f0-9]{7,64}", anchor), "current_research must end in a Git commit ID")
    commit = git(repo, "rev-parse", "--verify", f"{anchor}^{{commit}}")
    require(Path(git(repo, "rev-parse", "--show-toplevel")).resolve() == repo, "--repo must be the Git worktree root")
    require(repo != output and repo not in output.parents, "--output-dir must be outside the experiment worktree")
    verify_checkout(repo, commit)

    evaluation = {key: eval_spec[key] for key in ("split", "primary_metric", "metric_goal")}
    require(evaluation["split"] in ("validation", "val", "dev"), "only a validation split is accepted")
    require(evaluation["metric_goal"] in ("maximize", "minimize"), "invalid metric direction")
    require(isinstance(evaluation["primary_metric"], str) and evaluation["primary_metric"] not in ("", "split", "dataset"),
            "supply a distinct primary metric key")
    evaluator = (repo / eval_spec["path"]).resolve()
    require(evaluator.is_file() and repo in evaluator.parents, "evaluation_source.path must name a worktree file")
    git(repo, "ls-files", "--error-unmatch", "--", str(evaluator.relative_to(repo)))
    validation = (repo / eval_spec["validation_path"]).resolve()
    baseline = (repo / settings["baseline_results"]).resolve()
    dataset = campaign["dataset"]
    require(isinstance(dataset, str) and dataset.strip(), "specify the validation dataset name")
    score = metric_value(read(baseline), evaluation, dataset)

    axes = spec["variant_axes"]
    baseline_values = settings["baseline_values"]
    require(isinstance(axes, dict) and axes and isinstance(baseline_values, dict) and axes.keys() == baseline_values.keys(),
            "baseline_values must specify each variant axis")
    axis_flags = spec.get("axis_flag_map", {})
    require(isinstance(axis_flags, dict), "axis_flag_map must be an object")
    dimensions = []
    for name, values in axes.items():
        flag = axis_flags.get(name, "--" + name.replace("_", "-"))
        require(re.fullmatch(r"--[A-Za-z][A-Za-z0-9_-]*", flag), f"invalid flag for axis {name}")
        require(isinstance(values, list) and values and all(isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_.+,-]+", v)
                                                           for v in values),
                f"axis {name} must list nonempty literal strings")
        require(len(values) == len(set(values)) and baseline_values[name] in values,
                f"axis {name} requires unique values including the baseline")
        dimensions.append({"name": name, "flag": flag, "values": values, "baseline": baseline_values[name]})
    flags = {dimension["flag"] for dimension in dimensions}
    require(len(flags) == len(dimensions), "each axis needs its own flag")
    command = shlex.split(spec["base_command"])
    require(command and command[0] not in ("{validation}", "{metrics}"), "a base command is required")
    for placeholder in ("{validation}", "{metrics}"):
        require(sum(arg == placeholder for arg in command) == 1 and sum(arg.count(placeholder) for arg in command) == 1,
                f"base_command must contain {placeholder} exactly once as a standalone argument")
    require(not any(arg.split("=", 1)[0] in flags for arg in command), "base_command already sets a variant flag")

    mode = settings["backend"]
    require(mode in ("local", "linux-gpu"), "backend must be local or linux-gpu")
    require(RUNNER.is_file(), "install the experiment-run skill beside research-explore")
    target = {"backend": mode, "host": socket.gethostname()}
    gpu_seconds = 0
    if mode == "linux-gpu":
        require(sys.platform.startswith("linux") and QUEUE.is_file(), "run Linux GPU plans on the GPU host with experiment-queue installed")
        require(shutil.which("screen") and shutil.which("nvidia-smi"), "Linux GPU queue needs screen and nvidia-smi")
        gpus = settings["gpus"]
        require(isinstance(gpus, list) and gpus and all(type(g) is int and g >= 0 for g in gpus)
                and len(gpus) == len(set(gpus)), "specify distinct authorized GPU indices")
        conda = settings["conda"]
        require(isinstance(conda, str) and re.fullmatch(r"[A-Za-z0-9_./-]+", conda) and not conda.startswith("-"),
                "specify a valid Conda environment")
        target.update(gpus=gpus, conda=conda)
        gpu_seconds = positive_seconds(budget["max_gpu_hours"])
    timeout, maximum = settings["probe_timeout_seconds"], settings["max_probes"]
    require(type(timeout) is int and timeout > 0 and type(maximum) is int and maximum > 0,
            "probe_timeout_seconds and max_probes must be positive integers")
    return {
        "repo": str(repo), "output": str(output), "commit": commit, "dataset": dataset,
        "evaluation": evaluation, "evaluator": file_id(evaluator), "validation": file_id(validation),
        "baseline": file_id(baseline), "baseline_score": score, "axes": dimensions, "argv_template": command,
        "target": target, "wall_seconds": positive_seconds(budget["max_runtime_hours"]),
        "gpu_seconds": gpu_seconds, "probe_timeout_seconds": timeout, "max_probes": maximum,
        "evidence_label": LABEL,
    }


@contextmanager
def exclusive(path):
    with path.open("a", encoding="utf-8") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise CampaignError(f"already active: {path.name}") from exc
        yield


def is_locked(path):
    if not path.exists():
        return False
    try:
        with exclusive(path):
            return False
    except CampaignError:
        return True


def read_state(output):
    state = read(output / "state.json")
    require(digest(state["plan"]) == state["fingerprint"] and state["plan"]["output"] == str(output),
            "saved campaign does not match its authorization")
    return state


def next_values(plan, state):
    best = state["best"]["values"]
    tried = {frozenset((axis["name"], axis["baseline"]) for axis in plan["axes"])}
    tried.update(frozenset(p["values"].items()) for p in state["probes"])
    for axis in plan["axes"]:
        for value in axis["values"]:
            if value != best[axis["name"]]:
                candidate = {**best, axis["name"]: value}
                if frozenset(candidate.items()) not in tried:
                    return candidate
    return None


def probe_argv(plan, values, metrics):
    inputs = {"{validation}": plan["validation"]["path"], "{metrics}": str(metrics)}
    argv = [inputs.get(item, item) for item in plan["argv_template"]]
    return argv + [axis["flag"] + "=" + values[axis["name"]] for axis in plan["axes"]]


def verify_result(plan, probe_id, slot, values):
    manifest_path = slot / "runs" / probe_id / probe_id / "run_manifest.json"
    metrics = slot / "metrics.json"
    manifest = read(manifest_path)
    require(manifest.get("run_id") == probe_id and manifest.get("experiment_id") == probe_id,
            "run manifest does not identify this probe")
    require(manifest.get("configuration_identity", {}).get("card_revision") == digest(plan)
            and manifest.get("card_sha256") == file_id(slot / "card.json")["sha256"], "run card does not match authorization")
    require(manifest.get("command") == probe_argv(plan, values, metrics), "run command does not match authorization")
    require(manifest.get("code_identity", {}).get("commit") == plan["commit"]
            and not manifest["code_identity"].get("tracked_source_dirty"), "run code differs from the approved checkout")
    require(manifest.get("exit_code") == 0 and manifest.get("timed_out") is False, "probe failed, timed out, or was cancelled")
    metrics_id = file_id(metrics)
    require(any(a["kind"] == "metrics" and a["path"] == metrics_id["path"] and a["sha256"] == metrics_id["sha256"]
                for a in manifest.get("artifacts", [])), "fresh probe metrics are missing or have changed")
    return metric_value(read(metrics), plan["evaluation"], plan["dataset"])


def worker(output, probe_id):
    state = read_state(output)
    plan = state["plan"]
    probe = state["probes"][-1]
    require(probe["id"] == probe_id and probe["status"] == "launching", "probe is not the active authorized slot")
    slot = output / "probes" / probe_id
    started = time.monotonic()
    with exclusive(slot / "worker.lock"):
        require(not (slot / "probe.json").exists(), "probe already has a final receipt")
        receipt = {"id": probe_id, "status": "failed", "evidence_label": LABEL}
        try:
            repo = Path(plan["repo"])
            verify_inputs(plan)
            target = plan["target"]
            if target["backend"] == "linux-gpu":
                require(os.environ.get("CUDA_VISIBLE_DEVICES") in {str(g) for g in target["gpus"]},
                        "the queue did not assign an authorized GPU")
            remaining = min(probe["reserved_seconds"], int(state["deadline"] - time.time()))
            require(remaining > 0 and not (output / "STOP").exists(), "campaign deadline or stop request")
            metrics = slot / "metrics.json"
            require(not metrics.exists() and not (slot / "runtime").exists() and not (slot / "runs").exists(),
                    "probe output or runtime already exists")
            card = slot / "card.json"
            atomic_write_json(card, {"experiment_id": probe_id, "card_revision": state["fingerprint"],
                                     "approved": True, "paper_evidence_eligible": False, "evidence_label": LABEL,
                                     "datasets": [plan["dataset"]], "seed_protocol": {"scope": "fixed approved command"}})
            command = [sys.executable, str(RUNNER), "run", "--card", str(card), "--run-root", str(slot / "runs"),
                       "--runtime-root", str(slot / "runtime"), "--stop-file", str(output / "STOP"),
                       "--run-id", probe_id, "--timeout-seconds", str(remaining), "--metric-file", str(metrics),
                       "--", *probe_argv(plan, probe["values"], metrics)]
            result = subprocess.run(command, cwd=repo, stdin=subprocess.DEVNULL, check=False)
            require(result.returncode == 0, "experiment-run could not write its manifest")
            verify_inputs(plan)
            score = verify_result(plan, probe_id, slot, probe["values"])
            receipt.update(status="succeeded", score=score)
        except ScopeChanged as exc:
            receipt.update(status="blocked", reason=str(exc))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            receipt["reason"] = str(exc)
        receipt["elapsed_seconds"] = math.ceil(time.monotonic() - started)
        atomic_write_json(slot / "probe.json", receipt)
    return int(receipt["status"] != "succeeded")


def start_process(argv, path, local=False):
    env = None
    if local:
        env = {**os.environ, "CUDA_VISIBLE_DEVICES": "", "HIP_VISIBLE_DEVICES": "",
               "ROCR_VISIBLE_DEVICES": "", "NVIDIA_VISIBLE_DEVICES": "void"}
    with path.open("ab") as log:
        return subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                start_new_session=True, env=env)


def start_queue(state, slot, command, resume):
    manifest = slot / "queue.json"
    queue_state = slot / "queue-state.json"
    plan = state["plan"]
    if not resume:
        target = plan["target"]
        atomic_write_json(manifest, {"project": "validation-probe", "cwd": plan["repo"], "conda": target["conda"],
                                     "gpus": target["gpus"], "max_parallel": 1, "strict": True,
                                     "stop_file": str(Path(plan["output"]) / "STOP"), "deadline_epoch": state["deadline"],
                                     "phases": [{"name": "probe", "jobs": [{"id": slot.name, "cmd": shlex.join(command),
                                                "expected_output": str(slot / "probe.json")}]}]})
    if is_locked(Path(str(queue_state) + ".lock")):
        return None
    return start_process([sys.executable, str(QUEUE), "--manifest", str(manifest), "--state", str(queue_state),
                          "--log-dir", str(slot), "--poll", "1"], slot / "queue.log")


def wait_probe(state, probe, resume=False):
    output = Path(state["plan"]["output"])
    slot = output / "probes" / probe["id"]
    receipt = slot / "probe.json"
    gpu = state["plan"]["target"]["backend"] == "linux-gpu"
    command = [sys.executable, str(SCRIPT), "_probe", str(output), probe["id"]]
    process = None
    if gpu and (not resume or (slot / "queue.json").is_file()):
        process = start_queue(state, slot, command, resume)
    elif not resume:
        process = start_process(command, slot / "worker.log", local=True)
    end_grace = time.monotonic() + GRACE_SECONDS
    while True:
        if gpu and (slot / "queue-state.json").exists():
            queue_state = read(slot / "queue-state.json")
            job = next(j for j in queue_state["jobs"] if j["id"] == probe["id"])
            if job["status"] == "completed" and receipt.is_file():
                return read(receipt)
            if job["status"] == "stuck":
                if receipt.is_file():
                    outcome = read(receipt)
                    if outcome.get("status") in ("failed", "blocked"):
                        return outcome
                if job.get("attempts") == 0:
                    return {"id": probe["id"], "status": "failed", "reason": job.get("error"), "elapsed_seconds": 0}
                return None
        if not gpu and receipt.is_file():
            return read(receipt)
        worker_active = is_locked(slot / "worker.lock")
        queue_active = gpu and is_locked(slot / "queue-state.json.lock")
        if process is not None and process.poll() is not None:
            process = None
        if not (process or worker_active or queue_active) and time.monotonic() >= end_grace:
            return None
        time.sleep(0.2)


def finish(output, state, status, reason):
    state.update(status=status, reason=reason)
    lines = ["# 探索简报", "", f"- 状态与原因：{status} · {reason}",
             f"- 授权指纹：`{state['fingerprint']}`", f"- 证据等级：`{LABEL}`",
             f"- 基线与当前最佳：{state['plan']['baseline_score']} → {state['best']['score']}",
             f"- GPU 已记账秒数：{state['used_gpu_seconds']}", "",
             "## 探针和审阅范围", "", "运行状态为执行核验。科学判断和正式评测仍需独立处理。", ""]
    for probe in state["probes"]:
        folder = f"probes/{probe['id']}"
        metrics = f" · [指标]({folder}/metrics.json)" if probe["status"] == "succeeded" else ""
        link = f"[运行目录]({folder}/)"
        detail = probe.get("score") if probe["status"] == "succeeded" else probe.get("reason", "")
        lines.append(f"- {probe['id']} · {probe['status']} · {probe['values']} · {detail} · {link}{metrics}")
    lines.extend(["", "## 建议下一步", "",
                  "暂停时先核对停止原因和已有运行。探索结束后，值得跟进的配置进入正式实验计划。", ""])
    brief = output / "brief.md"
    tmp = brief.with_suffix(".tmp")
    tmp.write_text("\n".join(lines), encoding="utf-8")
    tmp.replace(brief)
    atomic_write_json(output / "state.json", state)
    return 1 if status == "paused" else 0


def drive(output, state):
    plan = state["plan"]
    gpu = plan["target"]["backend"] == "linux-gpu"
    while True:
        resume = bool(state["probes"] and state["probes"][-1]["status"] == "launching")
        if resume:
            probe = state["probes"][-1]
        else:
            if (output / "STOP").exists():
                return finish(output, state, "stopped", "stop requested")
            values = next_values(plan, state)
            remaining = min(plan["probe_timeout_seconds"], int(state["deadline"] - time.time()))
            if gpu:
                remaining = min(remaining, plan["gpu_seconds"] - state["used_gpu_seconds"])
            if remaining <= 0 or len(state["probes"]) >= plan["max_probes"]:
                return finish(output, state, "completed", "budget exhausted")
            if values is None:
                return finish(output, state, "completed", "no untried authorized neighbour")
            probe_id = "probe-" + uuid.uuid4().hex[:16]
            (output / "probes" / probe_id).mkdir(parents=True)
            probe = {"id": probe_id, "values": values, "status": "launching", "reserved_seconds": remaining}
            state["probes"].append(probe)
            atomic_write_json(output / "state.json", state)
        result = wait_probe(state, probe, resume)
        if result is None:
            return finish(output, state, "paused", f"{probe['id']} launch or outcome is uncertain")
        require(result.get("id") == probe["id"], "unexpected probe receipt")
        probe.update(status=result["status"], reason=result.get("reason"),
                     elapsed_seconds=result["elapsed_seconds"], evidence_label=LABEL)
        if gpu:
            state["used_gpu_seconds"] += min(probe["reserved_seconds"], probe["elapsed_seconds"])
        if result["status"] == "succeeded":
            score = verify_result(plan, probe["id"], output / "probes" / probe["id"], probe["values"])
            probe["score"] = score
            best = state["best"]["score"]
            improved = score > best if plan["evaluation"]["metric_goal"] == "maximize" else score < best
            if improved:
                state["best"] = {"values": probe["values"], "score": score, "probe_id": probe["id"]}
        if result["status"] == "blocked":
            return finish(output, state, "paused", str(probe["reason"]))
        atomic_write_json(output / "state.json", state)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["_probe"] and len(argv) == 3:
        try:
            return worker(Path(argv[1]).resolve(), argv[2])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(f"campaign worker: {exc}", file=sys.stderr)
            return 2
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for name in ("plan", "run", "status", "stop", "resume"):
        sub = commands.add_parser(name)
        sub.add_argument("--output-dir", type=Path, required=True)
        if name in ("plan", "run"):
            sub.add_argument("--campaign", type=Path, required=True)
            sub.add_argument("--repo", type=Path, required=True)
        if name == "run":
            sub.add_argument("--approve", required=True)
    args = parser.parse_args(argv)
    paths = (Path.cwd(), getattr(args, "repo", None), args.output_dir)
    if args.mode in ("run", "resume") and any((base / ".researchbox").exists() for item in paths if item
           for base in (Path(item).resolve(), *Path(item).resolve().parents)):
        raise SystemExit("Managed project: use experiment-pipeline workflow.py status / dispatch")
    output = args.output_dir.resolve()
    try:
        if args.mode in ("plan", "run"):
            plan = build_plan(args.campaign.resolve(), args.repo.resolve(), output)
            fingerprint = digest(plan)
            if args.mode == "plan":
                print(json.dumps({"fingerprint": fingerprint, "plan": plan}, ensure_ascii=False, indent=2))
                return 0
            require(args.approve == fingerprint, "approval fingerprint differs from the current plan")
            require(not output.exists() or (output.is_dir() and not any(output.iterdir())),
                    "use a fresh output directory, or resume the saved campaign")
            output.mkdir(parents=True, exist_ok=True)
            state = {"plan": plan, "fingerprint": fingerprint, "campaign": str(args.campaign.resolve()),
                     "status": "running", "deadline": int(time.time()) + plan["wall_seconds"], "probes": [],
                     "used_gpu_seconds": 0, "best": {"score": plan["baseline_score"],
                                                    "values": {axis["name"]: axis["baseline"] for axis in plan["axes"]}}}
        else:
            state = read_state(output)
            if args.mode == "status":
                print(json.dumps(state, ensure_ascii=False, indent=2))
                return 0
            if args.mode == "stop":
                if state["status"] in ("completed", "stopped"):
                    return 0
                (output / "STOP").touch()
                if is_locked(output / "controller.lock"):
                    return 0
                plan = state["plan"]
            else:
                require(state["status"] != "completed", "campaign is complete")
                plan = build_plan(Path(state["campaign"]), Path(state["plan"]["repo"]), output)
                require(digest(plan) == state["fingerprint"], "saved approval no longer matches the campaign")
        repo = Path(plan["repo"])
        lock = Path(git(repo, "rev-parse", "--absolute-git-dir")) / "researchbox-campaign.lock"
        owner = lock.with_suffix(".json")
        with exclusive(lock), exclusive(output / "controller.lock"):
            if owner.exists():
                previous = Path(read(owner)["output"])
                if previous != output:
                    require(read_state(previous)["status"] in ("stopped", "completed"),
                            f"another campaign owns this worktree: {previous}")
            if args.mode == "run":
                require(not (output / "state.json").exists(), "campaign already initialized")
            elif args.mode == "resume":
                state = read_state(output)
                require(state["status"] != "completed" and digest(plan) == state["fingerprint"],
                        "campaign changed while acquiring the controller lock")
                if state["status"] == "stopped":
                    (output / "STOP").unlink(missing_ok=True)
            else:
                state = read_state(output)
                if state["status"] in ("completed", "stopped"):
                    return 0
            state["status"] = "running"
            atomic_write_json(output / "state.json", state)
            atomic_write_json(owner, {"output": str(output)})
            try:
                return drive(output, state)
            except (KeyboardInterrupt, OSError, ValueError, KeyError, TypeError) as exc:
                return finish(output, read_state(output), "paused", str(exc) or "controller interrupted")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"campaign: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
