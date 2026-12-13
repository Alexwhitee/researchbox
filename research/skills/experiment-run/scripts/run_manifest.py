#!/usr/bin/env python3
"""run_manifest.py: run one experiment command and write a run manifest; validate manifests.

Stdlib only. The manifest records what is needed to say how a result was produced:
the command, card identity, code identity (git commit, dirty flag, hashes of the code
and config directories), a data/seed declaration copied from the card, the Python and
GPU environment, timestamps, exit status, the log, raw metric files and artifact hashes,
and an explicit list of what is missing. A run with missing declarations is PARTIAL and
must not be described as reproducible.

Run (writes runs/<run_id>/ with run.log, environment.json, run_manifest.json):
    python run_manifest.py run --card cards/E0001.json --run-root runs \\
        --code-dir src --config-dir configs \\
        --metric-file results/metrics.json --artifact results/model.pt \\
        --timeout-seconds 3600 -- python train.py --config configs/e0001.yaml --seed 1

Validate (schema-level; add --check-files to re-hash the files on disk):
    python run_manifest.py validate runs/run-abc123/run_manifest.json [--check-files]

The card is a JSON file (YAML is accepted when PyYAML is installed) with at least:
    experiment_id, card_revision, datasets (list), seed_protocol (object), approved (true)
Optional: method_variant, paper_evidence_eligible (bool), card_status ("approved").
The run refuses a card that is not approved. The command is executed without a shell
(`shell=False`) in the current directory; nothing is uploaded anywhere.

Exit codes: run: the experiment's own exit code is recorded in the manifest, and this script
exits 0 when a manifest was written, 2 on a refused or invalid request. validate: 0 valid,
1 invalid, 2 unreadable.
"""

import argparse
import hashlib
import re
import shlex
import time
import threading
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0"
HEX64 = re.compile(r"^[a-f0-9]{64}$")
REQUIRED = [
    "schema_version", "run_id", "experiment_id", "card_path", "card_sha256", "command", "started_at",
    "ended_at", "exit_code", "timed_out", "log_path", "environment_path", "environment_sha256",
    "code_identity", "configuration_identity", "data_identity", "artifacts", "manifest_completeness",
    "missing_declarations",
]


class RunError(Exception):
    pass


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_sha256(path, file_hash=sha256_file):
    """Hash of file names and contents under a directory; None if missing or empty."""
    root = Path(path)
    if not root.is_dir():
        return None
    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if not files:
        return None
    h = hashlib.sha256()
    for p in files:
        h.update(p.relative_to(root).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(file_hash(p).encode("ascii"))
        h.update(b"\0")
    return h.hexdigest()


def probe(cmd, cwd=None, timeout=5):
    try:
        r = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout, shell=False, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = r.stdout.strip()
    return out if r.returncode == 0 and out else None


def git_identity(code_dir, config_dir):
    commit = probe(["git", "rev-parse", "HEAD"])
    dirty = None
    if commit:
        paths = [str(p) for p in (code_dir, config_dir) if p]
        status = probe(["git", "status", "--porcelain", "--", *paths]) if paths else probe(["git", "status", "--porcelain"])
        dirty = bool(status)
    return {
        "commit": commit,
        "tracked_source_dirty": dirty,
        "src_tree_sha256": tree_sha256(code_dir) if code_dir else None,
        "configs_tree_sha256": tree_sha256(config_dir) if config_dir else None,
    }


def environment_snapshot():
    packages = sorted(
        ({"name": d.metadata.get("Name") or "unknown", "version": d.version} for d in importlib.metadata.distributions()),
        key=lambda x: (x["name"].lower(), x["version"]),
    )
    gpu = None
    if shutil.which("nvidia-smi"):
        gpu = probe(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"])
    return {
        "python": sys.version, "python_executable": sys.executable, "platform": platform.platform(),
        "machine": platform.machine(), "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
        "gpu": gpu, "packages": packages,
    }


def load_card(path):
    text = Path(path).read_text(encoding="utf-8")
    if str(path).lower().endswith((".yaml", ".yml")):
        try:
            import yaml
        except ImportError:
            raise RunError("PyYAML is not installed (pip install pyyaml); or give the card as JSON")
        card = yaml.safe_load(text)
    else:
        card = json.loads(text)
    if not isinstance(card, dict):
        raise RunError("the card must be a mapping")
    return card


def artifact_entry(path, kind):
    p = Path(path)
    if not p.is_file():
        raise RunError(f"declared {kind} file does not exist: {path}")
    return {"kind": kind, "path": p.as_posix(), "sha256": sha256_file(p), "size_bytes": p.stat().st_size}


def check_card(card):
    problems = []
    for key in ("experiment_id", "card_revision"):
        if key not in card:
            problems.append(f"card lacks `{key}`")
    flags = [card[key] == "approved" for key in ("card_status", "status") if key in card]
    if "approved" in card:
        flags.append(card["approved"] is True)
    if not flags or not all(flags):
        problems.append("card is not approved (set approved: true only after the author or orchestrator approved it)")
    if card.get("paper_evidence_eligible") and (card.get("evidence_label") == "PRELIMINARY_NON_PAPER"
                                               or card.get("mode") in ("debug", "cheap_evaluation", "diagnostic")):
        problems.append("preliminary evidence cannot be formal")
    return problems


def run_managed(args, command, run_id):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "shared"))
    from runtime_runner import run_persistent_command

    finished = threading.Event()
    runtime_root = Path(args.runtime_root)

    def relay_stop():
        while not finished.wait(0.1):
            if args.stop_file and Path(args.stop_file).exists():
                cancel = runtime_root / run_id / "CANCEL"
                if cancel.parent.is_dir():
                    cancel.touch()
                    return

    if args.stop_file and Path(args.stop_file).exists():
        return "[STOP requested before launch]\n", 130, False
    watcher = threading.Thread(target=relay_stop, daemon=True)
    watcher.start()
    try:
        result = run_persistent_command(repo=getattr(args, "frozen_root", Path.cwd()), command=shlex.join(command),
                                        timeout=args.timeout_seconds, runtime_root=runtime_root,
                                        child_env=getattr(args, "child_env", None),
                                        managed_snapshot=hasattr(args, "frozen_root"),
                                        run_id=run_id)
    finally:
        finished.set()
        watcher.join()
    status = result["runtime_status"]
    exit_code = {"timed_out": 124, "cancelled": 130, "blocked": 127}.get(status, result.get("returncode"))
    output = f"[managed runtime: {runtime_root / run_id}; status: {status}]\n"
    output += (result.get("stdout") or "") + (result.get("stderr") or "")
    return output, exit_code if type(exit_code) is int else 1, status == "timed_out"


def do_run(args, frozen=None):
    command = args.command[1:] if args.command and args.command[0] == "--" else args.command
    if not command:
        raise RunError("a command is required after --")
    card = load_card(args.card)
    if card.get("workflow") and not frozen:
        raise RunError("managed execution card requires workflow dispatch")
    problems = check_card(card)
    if problems:
        raise RunError("refusing to run: " + "; ".join(problems))
    card_bytes = Path(args.card).read_bytes()
    exp_id = str(card["experiment_id"])
    run_id = args.run_id or f"run-{uuid.uuid4().hex[:12]}"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", run_id):
        raise RunError("invalid run ID")
    if args.runtime_root and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", exp_id):
        raise RunError("invalid managed experiment ID")
    run_dir = Path(args.run_root) / exp_id / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    if frozen:
        args.frozen_root = Path(frozen["path"]).resolve()
        if tree_sha256(args.frozen_root) != frozen["sha256"]:
            raise RunError("source snapshot changed")
        if hasattr(args, "product_dir"):
            args.product_dir.mkdir()
        else:
            args.child_env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
        args.child_env.pop("PYTHONPATH", None)
        if not card["workflow"]["gpu"]:
            args.child_env["CUDA_VISIBLE_DEVICES"] = ""
        args.card = str(run_dir / "execution_card.json")
        Path(args.card).write_bytes(card_bytes)
    log_path = run_dir / "run.log"

    existing = {p: Path(p).stat() for p in args.metric_file if Path(p).is_file()}
    started = now_iso()
    timer = time.monotonic()
    try:
        if args.runtime_root:
            output, exit_code, timed_out = run_managed(args, getattr(args, "runtime_command", command), run_id)
            if hasattr(args, "product_dir"):
                for name in args.metric_file:
                    product = args.product_dir / Path(name).name
                    if product.is_file() and not product.is_symlink():
                        product.replace(name)
        else:
            done = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", timeout=args.timeout_seconds,
                                  shell=False, check=False)
            output, exit_code, timed_out = done.stdout, done.returncode, False
    except subprocess.TimeoutExpired as e:
        partial = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        output, exit_code, timed_out = partial + "\n[TIMEOUT]\n", 124, True
    except OSError as e:
        output, exit_code, timed_out = f"[could not start command: {e}]\n", 127, False
    ended = now_iso()
    duration = time.monotonic() - timer
    log_path.write_text(output, encoding="utf-8")
    env_path = run_dir / "environment.json"
    env_path.write_text(json.dumps(environment_snapshot(), indent=2, ensure_ascii=False), encoding="utf-8")

    artifacts = [artifact_entry(log_path, "log")]
    missing = []
    for kind, paths in (("metrics", args.metric_file), ("artifact", args.artifact)):
        for p in paths:
            try:
                if kind == "metrics" and Path(p).is_file():
                    stat = Path(p).stat()
                    if not stat.st_size or (p in existing and
                            (stat.st_ino, stat.st_mtime_ns, stat.st_size) ==
                            (existing[p].st_ino, existing[p].st_mtime_ns, existing[p].st_size)):
                        missing.append(f"empty_or_stale_metrics: {p}")
                        continue
                artifacts.append(artifact_entry(p, kind))
            except RunError as e:
                missing.append(f"declared_{kind}_not_found: {p}")
                print(f"warning: {e}", file=sys.stderr)

    code_identity = git_identity(args.code_dir, args.config_dir)
    code_identity["command_sha256"] = hashlib.sha256(json.dumps(command, ensure_ascii=False).encode("utf-8")).hexdigest()
    if frozen:
        code_identity.update(snapshot=frozen, src_tree_sha256=tree_sha256(args.frozen_root))
        if code_identity["src_tree_sha256"] != frozen["sha256"]:
            missing.append("source snapshot changed during execution")
    elif code_identity["commit"] is None:
        missing.append("git_commit (not a git checkout)")
    elif code_identity["tracked_source_dirty"]:
        missing.append("clean_source (tracked code or config has uncommitted changes)")
    if not card.get("seed_protocol"):
        missing.append("seed_protocol")
    if not card.get("datasets"):
        missing.append("datasets")
    if card.get("paper_evidence_eligible") and not any(a["kind"] == "metrics" for a in artifacts):
        missing.append("raw_metrics_artifact")

    manifest = {
        "schema_version": "1.1" if frozen else SCHEMA_VERSION, "run_id": run_id, "experiment_id": exp_id,
        "duration_seconds": duration,
        "card_path": Path(args.card).as_posix(), "card_sha256": hashlib.sha256(card_bytes).hexdigest(),
        "command": command, "started_at": started, "ended_at": ended, "exit_code": exit_code, "timed_out": timed_out,
        "log_path": log_path.as_posix(), "environment_path": env_path.as_posix(),
        "environment_sha256": sha256_file(env_path), "code_identity": code_identity,
        "configuration_identity": {
            "card_revision": card["card_revision"], "method_variant": card.get("method_variant"),
            "config_tree_sha256": code_identity["configs_tree_sha256"],
        },
        "data_identity": {"datasets": card.get("datasets", []), "seed_protocol": card.get("seed_protocol", {})},
        "artifacts": artifacts,
        "manifest_completeness": "COMPLETE" if not missing else "PARTIAL",
        "missing_declarations": missing,
    }
    if frozen and card["workflow"].get("idea"):
        manifest["idea"] = card["workflow"]["idea"]
        code_identity.update(commit=manifest["idea"]["head_sha"], tracked_source_dirty=manifest["idea"]["dirty"])
    if frozen and card["workflow"].get("comparison"):
        manifest["comparison"] = card["workflow"]["comparison"]
    mpath = run_dir / "run_manifest.json"
    manifest["run_manifest_path"] = mpath.as_posix()
    errors = validate_manifest(manifest)
    if errors:
        raise RunError("internal error, manifest invalid: " + "; ".join(errors))
    if args.runtime_root:
        from runtime_runner import atomic_write_json
        atomic_write_json(mpath, manifest)
    else:
        mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(mpath)
    print(f"exit_code={exit_code} timed_out={timed_out} completeness={manifest['manifest_completeness']}")
    for m in missing:
        print(f"  missing: {m}")
    return 0


def validate_manifest(m, check_files=False, base=None, *, file_hash=sha256_file):
    """Return a list of problems (empty when valid)."""
    errors = []
    if not isinstance(m, dict):
        return ["manifest must be an object"]
    for key in REQUIRED:
        if key not in m:
            errors.append(f"missing field `{key}`")
    if errors:
        return errors
    if m["schema_version"] not in (SCHEMA_VERSION, "1.1"):
        errors.append("unsupported schema_version")
    if not (isinstance(m["command"], list) and m["command"] and all(isinstance(c, str) for c in m["command"])):
        errors.append("command must be a non-empty list of strings")
    for key in ("card_sha256", "environment_sha256"):
        if not HEX64.match(str(m[key])):
            errors.append(f"{key} is not a sha256 hex digest")
    if not isinstance(m["exit_code"], int) or isinstance(m["exit_code"], bool):
        errors.append("exit_code must be an integer")
    if not isinstance(m["timed_out"], bool):
        errors.append("timed_out must be a boolean")
    for key in ("code_identity", "configuration_identity", "data_identity"):
        if not isinstance(m[key], dict):
            errors.append(f"{key} must be an object")
    ci = m["code_identity"] if isinstance(m["code_identity"], dict) else {}
    if m["schema_version"] == "1.1":
        snap = ci.get("snapshot") or {}
        if not isinstance(snap, dict) or not snap.get("path") or not HEX64.fullmatch(str(snap.get("sha256"))):
            errors.append("missing source snapshot")
        elif m["manifest_completeness"] == "COMPLETE" and ci.get("src_tree_sha256") != snap["sha256"]:
            errors.append("source differs from frozen snapshot")
        elif check_files:
            root = Path(base or ".").resolve()
            directory = root / snap["path"]
            if (not directory.resolve().is_relative_to(root) or directory.resolve() != directory
                    or any(p.is_symlink() for p in directory.rglob("*")) or tree_sha256(directory, file_hash) != snap["sha256"]):
                errors.append("snapshot missing or changed")
            card = root / m["card_path"]
            if (not card.resolve().is_relative_to(root) or card.resolve() != card
                    or not card.is_file() or file_hash(card) != m["card_sha256"]):
                errors.append("execution card missing or changed")
            else:
                try:
                    frozen = json.loads(card.read_text(encoding="utf-8"))
                    binding = frozen["workflow"]
                    if (binding["source"] != snap["sha256"] or binding["run_id"] != m["run_id"]
                            or frozen["experiment_id"] != m["experiment_id"] or check_card(frozen)
                            or frozen["card_revision"] != m["configuration_identity"]["card_revision"]):
                        errors.append("execution card differs from recorded identity")
                    idea = binding.get("idea")
                    if m.get("idea") != idea or (idea and (idea["snapshot_sha256"] != snap["sha256"]
                            or idea["head_sha"] != ci.get("commit") or idea["dirty"] != ci.get("tracked_source_dirty"))):
                        errors.append("execution card differs from recorded idea workspace")
                    if m.get("comparison") != binding.get("comparison"):
                        errors.append("execution card differs from recorded comparison")
                    data = root / binding["data"]["path"]
                    if (not data.resolve().is_relative_to(root) or data.resolve() != data
                            or not data.is_file() or file_hash(data) != binding["data"]["sha256"]):
                        errors.append("input data missing or changed")
                except (TypeError, KeyError, ValueError, OSError):
                    errors.append("invalid execution card binding")
            if hashlib.sha256(json.dumps(m["command"], ensure_ascii=False).encode()).hexdigest() != ci.get("command_sha256"):
                errors.append("command changed")
    for key in ("commit", "tracked_source_dirty", "src_tree_sha256", "configs_tree_sha256", "command_sha256"):
        if key not in ci:
            errors.append(f"code_identity lacks `{key}`")
    if ci.get("command_sha256") and not HEX64.match(str(ci["command_sha256"])):
        errors.append("code_identity.command_sha256 is not a sha256 hex digest")
    arts = m["artifacts"]
    if not (isinstance(arts, list) and arts):
        errors.append("artifacts must be a non-empty list (the log at least)")
        arts = []
    for a in arts:
        if not isinstance(a, dict) or a.get("kind") not in ("log", "metrics", "artifact") or not a.get("path") \
                or not HEX64.match(str(a.get("sha256", ""))) or not isinstance(a.get("size_bytes"), int):
            errors.append(f"bad artifact entry: {a}")
    if m["manifest_completeness"] not in ("COMPLETE", "PARTIAL"):
        errors.append("manifest_completeness must be COMPLETE or PARTIAL")
    if not isinstance(m["missing_declarations"], list):
        errors.append("missing_declarations must be a list")
    elif m["manifest_completeness"] == "COMPLETE" and m["missing_declarations"]:
        errors.append("COMPLETE manifest cannot list missing declarations")
    elif m["manifest_completeness"] == "PARTIAL" and not m["missing_declarations"]:
        errors.append("PARTIAL manifest must say what is missing")
    if check_files and not errors:
        base = Path(base or ".")
        for a in arts:
            p = base / a["path"]
            if m["schema_version"] == "1.1" and not p.resolve().is_relative_to(base.resolve()):
                errors.append("artifact outside project")
            elif not p.is_file():
                errors.append(f"artifact file missing on disk: {a['path']}")
            elif file_hash(p) != a["sha256"]:
                errors.append(f"artifact changed since the run (hash mismatch): {a['path']}")
        env = base / m["environment_path"]
        if (m["schema_version"] == "1.1" and not env.resolve().is_relative_to(base.resolve())) or (
                not env.is_file() or file_hash(env) != m["environment_sha256"]):
            errors.append("environment snapshot missing or changed")
    return errors


def do_validate(args):
    try:
        m = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read {args.manifest}: {e}", file=sys.stderr)
        return 2
    errors = validate_manifest(m, check_files=args.check_files, base=args.base)
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        return 1
    note = ""
    if m["manifest_completeness"] == "PARTIAL":
        note = " PARTIAL: do not call this run reproducible. Missing: " + "; ".join(m["missing_declarations"])
    print(f"valid ({m['manifest_completeness']}, exit_code={m['exit_code']}).{note}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a command and write run_manifest.json")
    r.add_argument("--card", required=True, help="approved experiment card (JSON or YAML)")
    r.add_argument("--run-root", default="runs", help="directory for run folders (default: runs)")
    r.add_argument("--code-dir", help="source directory to hash (e.g. src)")
    r.add_argument("--config-dir", help="config directory to hash (e.g. configs)")
    r.add_argument("--metric-file", action="append", default=[], help="raw metrics file to hash (repeatable)")
    r.add_argument("--artifact", action="append", default=[], help="other output file to hash (repeatable)")
    r.add_argument("--timeout-seconds", type=int, default=3600)
    r.add_argument("--run-id", help="caller-reserved run ID")
    r.add_argument("--runtime-root", help="managed runtime state, process-tree timeout and cancellation")
    r.add_argument("--stop-file", help="cancellation marker for the managed runtime")
    r.add_argument("command", nargs=argparse.REMAINDER, help="-- then the command to run")
    v = sub.add_parser("validate", help="check a run manifest")
    v.add_argument("manifest")
    v.add_argument("--check-files", action="store_true", help="re-hash the files named in the manifest")
    v.add_argument("--base", default=".", help="directory the manifest paths are relative to (default: .)")
    args = ap.parse_args(argv)
    try:
        paths = (Path.cwd(), *(getattr(args, k, None) for k in
                 ("card", "code_dir", "run_root", "config_dir", "runtime_root")),
                 *getattr(args, "metric_file", []), *getattr(args, "artifact", []))
        if args.cmd == "run" and any((base / ".researchbox").exists() for item in paths if item
               for base in (Path(item).resolve(), *Path(item).resolve().parents)):
            raise SystemExit("Managed project: use experiment-pipeline workflow.py status / dispatch")
        return do_run(args) if args.cmd == "run" else do_validate(args)
    except RunError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
