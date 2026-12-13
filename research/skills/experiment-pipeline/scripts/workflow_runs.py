"""Freeze approved Python experiments and reconcile local and strict GPU runs."""
from __future__ import annotations

from argparse import Namespace
from contextlib import redirect_stdout
import copy
import hashlib
import io
import inspect
import math
import os
from pathlib import Path
import re
import shlex
import socket
import sys
import tempfile
import time

from workflow_data import dataset, freeze_selection, independent
from workflow_state import artifact, digest, local, locked, log, now, read, require, sha, verification_hash, verify, write
from workflow_policy import (SCRIPTS, UNITS, check_action, contract, covered, limits, metric, verify_idea)
import workflow_comparison as comparison
import run_manifest as runner
import validate_cards as cards
import workflow_workspace as workspaces
import workflow_matrix as matrix
import workflow_statistics as stats

TRIAL = ("smoke", "pilot", "trial")
FORMAL = ("full", "supplement")
ALLOWED = {".py", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".txt", ".r", ".cpp", ".cu", ".h"}
EXCLUDE = re.compile(r"(?i)(^\.|__pycache__|^venv$|^node_modules$|credentials?|secrets?|password|token\b|private.key|id_rsa)")


def snapshot(root, names, source_root=None, evaluator=()):
    source_root = source_root or root
    require(isinstance(names, list) and names and len(names) == len(set(names)), "declare exact source files")
    files = {}
    h = hashlib.sha256()
    for name in sorted(names, key=Path):
        base = root if name in evaluator else source_root
        path = local(base, name)
        require(path.is_file() and path.relative_to(base).as_posix() == name and path.suffix.lower() in ALLOWED
                and not any(EXCLUDE.search(part) for part in Path(name).parts), f"excluded source: {name}")
        content = path.read_bytes()
        require(not re.search(rb"(?i)-----BEGIN .*PRIVATE KEY|(?:api[_-]?key|password|secret|token)\s*[:=]\s*['\"][^'\"]{6,}",
                              content), "redact protected values before snapshotting")
        files[name] = sha(path)
        h.update(name.encode() + b"\0" + files[name].encode() + b"\0")
    dest = "runs/_sources/" + h.hexdigest()
    directory = local(root, dest)
    if not directory.exists():
        directory.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".snapshot-", dir=directory.parent) as temporary:
            staged = Path(temporary) / "sources"
            for name, expected in files.items():
                out = local(staged, name)
                content = local(root if name in evaluator else source_root, name).read_bytes()
                require(hashlib.sha256(content).hexdigest() == expected, "working source changed during snapshot")
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(content)
                out.chmod(0o444)
            staged.rename(directory)
    result = dict(path=dest, sha256=h.hexdigest(), files=files)
    check_snapshot(root, result, source_root, evaluator)
    return result


def check_snapshot(root, snap, source_root=None, evaluator=()):
    directory = local(root, snap["path"])
    require(not any(p.is_symlink() for p in directory.rglob("*"))
            and runner.tree_sha256(directory) == snap["sha256"], "source snapshot changed")
    for name, expected in snap["files"].items():
        base = root if name in evaluator else source_root or root
        require(sha(local(base, name)) == expected, "working source changed; revalidate affected checks")


def check_batch_source(root, s, spec):
    source_root, identity = workspaces.source(root, s)
    require(spec.get("idea") == identity, "idea workspace identity changed; revalidate affected checks")
    version = spec.get("comparison") or spec.get("pilot_evaluator")
    evaluator = s["comparisons"][version]["evaluator"] if version else ()
    check_snapshot(root, spec["snapshot"], source_root, evaluator)


def fallback_remaining(s, decision):
    policy = s["fallback_policy"]
    balance = dict(policy["limits"])
    for batch in s["batches"]:
        if batch.get("fallback_policy") != decision:
            continue
        for job in batch["jobs"]:
            seconds = job.get("duration_seconds", 0)
            if batch["status"] == "running" and job["status"] in ("pending", "started"):
                seconds = job["seconds"]
            balance["wall_seconds"] -= seconds
            if batch["gpu"]:
                balance["gpu_seconds"] -= seconds
    return balance


def fallback_covered(s, spec):
    decision = spec.get("fallback_policy")
    if not decision:
        return True
    if decision != s.get("fallback_policy", {}).get("decision"):
        return False
    balance = fallback_remaining(s, decision)
    return all(balance[k] >= used for k, used in spec["cost"].items())


def projected(root, s):
    plan = read(local(root, s["plan"]))
    claims = contract(root, s)
    require(s["protocol"].get("formal", {}).keys() <= claims.keys(), "unknown claim in formal criteria")
    require(set(claims) == {r["id"] for r in plan["claims"]}, "plan and contract have different claims")
    for row in plan["claims"]:
        c = claims[row["id"]]
        require(all(row[k] == c[k] for k in ("statement", "minimum_convincing_evidence", "anti_claim"))
                and row["primary"] is (c["primary"].lower() == "true"), "claim differs from contract")
    errors, warnings, _ = cards.validate(plan)
    require(not errors and not warnings, f"invalid plan: {errors + warnings}")
    completed = {}
    for b in s["batches"]:
        if b["status"] == "success" and b["round"] == s["round"]:
            for job in b["jobs"]:
                completed[job["card_id"]] = (job["version"], b["approval"])
    for card in plan["cards"]:
        # Only actual receipts can unlock a dependency. A handwritten 'completed' cannot.
        past = completed.get(card["id"])
        if past and past[0] == cards.card_revision(card):
            card.update(status="completed", approval=past[1])
        else:
            card.update(status="draft", approval={})
        for key in ("card_status", "approved"):
            card.pop(key, None)
    return plan


def criterion(protocol, cid):
    default = dict(metric=protocol["metric"], direction=protocol["direction"])
    if protocol.get("scale") == "fraction":
        default["fraction"] = True
    return protocol.get("formal", {}).get(cid, default)


def paired_tool():
    try:
        import audit_scan
        import comparison_audit
    except ImportError as exc:
        raise ValueError("install result-audit before approving a paired job") from exc
    require(all(getattr(tool, "MANAGED_PAIR_VERSION", None) == 1 for tool in (audit_scan, comparison_audit)),
            "incompatible result-audit: install matching audit_scan.py and comparison_audit.py")
    return comparison_audit


def freeze_pair(root, scope, pair):
    audit = paired_tool()
    read_table = audit.read_table

    def units(name):
        require(name in scope["data"], "unit list outside authorized scope")
        return artifact(root, name)

    mode, controls = pair["metric"], pair["controls"]
    require(mode in audit.CONTROLS and isinstance(controls, dict)
            and all(controls.get(k) not in (None, "") for k in audit.CONTROLS[mode]), "missing paired controls")
    expected = units(pair["evaluation_units"])
    ids = set(read_table(verify(root, expected), ["unit_id"]))
    selections = []
    require(isinstance(pair["selection_sets"], list), "declare selection sets as a list")
    for entry in pair["selection_sets"]:
        selection = units(entry["units"])
        require(not ids.intersection(read_table(verify(root, selection), ["unit_id"])),
                "selection includes evaluation units")
        selections.append(dict(split=entry["split"], units=selection))
    return dict(metric=mode, controls=controls, evaluation_units=expected, selection_sets=selections)


def pair_files(pair):
    return [pair["evaluation_units"], *(item["units"] for item in pair["selection_sets"])]


def evaluations(batch, *, completed=False):
    # New labels, card IDs, timeouts or seeds do not make the same evaluation informative again.
    identities = {batch.get("dataset_hash", batch["data"]["sha256"]), *batch.get("data_identity", {}).values()}
    return {(job["claim_id"], fingerprint, tuple(job["argv"]))
            for job in batch["jobs"] if not completed or job["status"] == "success"
            for fingerprint in identities}


def check_supplement(s, spec):
    proposed = evaluations(spec)
    for batch in s["batches"]:
        if batch["round"] == spec["round"] and batch["kind"] in FORMAL and batch["id"] != spec["id"]:
            require(proposed.isdisjoint(evaluations(batch, completed=True)),
                    "duplicate supplement: same claim, data and evaluation")


def check_inputs(root, s, spec):
    file_hash = verification_hash()
    require(spec["context"] == digest([s["project_id"], s["round"], s["scope"], s["protocol"],
                                       s["artifacts"]["contract"], s["artifacts"]["inventory"]]),
            "authorization context changed")
    verify(root, s["artifacts"]["inventory"])
    if s.get("idea_dir"):
        verify_idea(root, s)
    check_batch_source(root, s, spec)
    comparison.check(root, s, spec, file_hash)
    verify(root, spec["data"], file_hash)
    if spec.get("units"):
        verify(root, spec["units"], file_hash)
    for b in [*s["batches"], spec]:
        if b.get("selection") and b.get("status", "success") == "success":
            verify(root, b["selection"], file_hash)
    plan = projected(root, s)
    index = {c["id"]: c for c in plan["cards"]}
    for j in spec["jobs"]:
        for ref in j.get("inputs", []):
            verify(root, ref, file_hash)
        if j.get("paired"):
            paired_tool()
            for entry in pair_files(j["paired"]):
                verify(root, entry, file_hash)
        c = index[j["card_id"]]
        require(j["version"] == cards.card_revision(c), "card changed; request a new batch")
        for dep in c["dependencies"]:
            require(index[dep]["status"] == "completed", "missing successful dependency")
            if c["mode"] == "ablation" and index[dep]["priority"] == "P0":
                verify(root, s["artifacts"]["ledger"])
                require(index[dep]["claim_id"] in s["writable"], "main result has not unlocked ablation")
    if spec["kind"] in FORMAL:
        if "data_identity" not in spec:
            identity, ids = dataset(root, spec["data"], spec.get("units"), file_hash)
            trials = [b for b in s["batches"] if b["kind"] in TRIAL and b["status"] == "success"]
            independent(root, trials, identity, ids, file_hash)
        require(s["checks"].get("pilot") == spec["snapshot"]["sha256"]
                and s["checks"].get("smoke") == spec["snapshot"]["sha256"], "missing smoke or pilot")
        require(s["checks"].get("protocol") == digest([s["protocol"], s["artifacts"]["contract"]]),
                "trial protocol changed")
        for b in s["batches"]:
            if b["kind"] in TRIAL and b["status"] == "success" and b["round"] == s["round"]:
                verify(root, b["data"], file_hash)
                if b.get("units"):
                    verify(root, b["units"], file_hash)
                for j in b["jobs"]:
                    verify(root, j["metrics"], file_hash)
                    verify(root, j["manifest"], file_hash)
                    require(j["version"] == cards.card_revision(index[j["card_id"]]), "trial card changed")
                    validate_result(root, b, j, receipt(root, b, j), file_hash)
        if spec["kind"] == "supplement":
            check_supplement(s, spec)
            for name in ("audit", "ledger"):
                verify(root, s["artifacts"][name])
            formal_sources(root, s, file_hash)
    file_hash.finish()
    return plan


def prepare(root, s, data):
    matrix.bind(root, s, data)
    kind = data["kind"]
    require(kind in TRIAL + FORMAL, "invalid batch kind")
    comparing = data.get("comparison", False)
    require(type(comparing) is bool, "comparison must be a boolean")
    fixed = comparison.active(s) if comparing else None
    require(not comparing or (fixed and kind in ("pilot", "trial")), "register a fixed evaluation before comparing a pilot")
    scope = s["scope"]
    forbidden = set(scope.get("forbid", []))
    actions = {"trial", kind} if kind in TRIAL else {"formal", "full", kind}
    if kind == "trial":
        actions.update(("smoke", "pilot"))
    require(s.get("trial_allowed") and not forbidden.intersection(actions | {"dispatch"}), "outside user scope")
    require(data["data"] in scope.get("data", []), "data outside authorized scope")
    source = artifact(root, data["data"])
    require(local(root, source["path"]).stat().st_size > 0, "empty data")
    units = None
    lists = {j["paired"]["evaluation_units"] for j in data["jobs"] if "paired" in j}
    if "evaluation_units" in data:
        lists.add(data["evaluation_units"])
    if lists:
        require(len(lists) == 1 and lists <= set(scope["data"]), "inconsistent or unauthorized unit list")
        units = artifact(root, lists.pop())
    file_hash = verification_hash()
    identity, ids = dataset(root, source, units, file_hash)
    dataset_hash = identity.get("canonical", identity.get("compact", source["sha256"]))
    checked_units = False
    split = data["split"]
    require(isinstance(split, str) and split.strip(), "missing split")
    if kind in TRIAL:
        require(split.lower() in ("validation", "dev", "val", "train" if kind == "smoke" else "pilot"),
                "use validation inputs for selection")
    else:
        require(data.get("independent") is True and split.lower() not in ("train", "validation", "dev", "val", "pilot")
                and all(b["data"]["sha256"] != source["sha256"] for b in s["batches"] if b["kind"] in TRIAL),
                "need an independent evaluation set")
        trials = [b for b in s["batches"] if b["kind"] in TRIAL and b["status"] == "success"]
        trials.extend(b for b in s["batches"] if b["kind"] in FORMAL and b["round"] != s["round"]
                      and any(j.get("started") or j.get("manifest") for j in b["jobs"]))
        checked_units = independent(root, trials, identity, ids, file_hash)
    require(not set(data["sources"]).intersection(scope.get("data", [])), "data must stay outside source snapshot")
    source_root, idea = workspaces.source(root, s)
    pilot_evaluator = s["checks"].get("pilot_evaluator") if kind in FORMAL else None
    evaluator = fixed or (s["comparisons"][pilot_evaluator] if pilot_evaluator else None)
    snap = snapshot(root, data["sources"], source_root, evaluator["evaluator"] if evaluator else ())
    if s.get("mandate"):
        if s["target"] == "review_ready" and kind in FORMAL:
            require(s.get("matrix") and s["protocol"].get("statistics"), "register matrix and statistics")
        require(set(snap["files"]) <= set(scope.get("sources", []) + scope.get("commands", [])),
                "source outside authorized files")
    gpu = data.get("gpu", False)
    require(type(gpu) is bool and (not gpu or scope.get("gpus")), "GPU not authorized")
    if gpu:
        require((not s.get("pilot_only") or (kind in FORMAL and "G3" in s["human_gates"]))
                and "gpu" not in forbidden, "local CPU only")
        require(scope.get("host") == socket.gethostname() and scope.get("conda"),
                "run on the authorized GPU host, with a named conda environment")
    if kind == "pilot":
        require(s["checks"].get("smoke") == snap["sha256"], "missing smoke for these sources")
    plan = projected(root, s)
    index = {c["id"]: c for c in plan["cards"]}
    batch_id = data["id"]
    require(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,48}", batch_id)
            and not any(b["id"] == batch_id for b in s["batches"]), "invalid or used batch id")
    jobs, per_card = [], {}
    for raw in data["jobs"]:
        c = index[raw["card_id"]]
        require(c["status"] == "draft" and c["mode"] in cards.MODES, "use a new card for additional work")
        require((kind in TRIAL) == (c["evidence_label"] == "PRELIMINARY_NON_PAPER"),
                "wrong evidence level for this batch")
        require(s["protocol"]["metric"] in c["metrics"], "primary metric changed")
        rule = criterion(s["protocol"], c["claim_id"])
        if kind in FORMAL:
            require(rule["metric"] in c["metrics"], "formal criterion outside the frozen card")
        argv = raw["argv"]
        require(isinstance(argv, list) and len(argv) >= 4 and all(isinstance(arg, str) for arg in argv)
                and argv[0] == "python" and argv[1].endswith(".py") and argv[1] in snap["files"]
                and argv[1] in scope.get("commands", []) and "{metrics}" in argv and "{data}" in argv,
                "expected authorized python script and {data}, {metrics} arguments")
        require(all(not Path(arg).is_absolute() and ".." not in Path(arg).parts and "://" not in arg for arg in argv),
                "use frozen relative paths and input placeholders")
        seconds = raw["timeout_seconds"]
        require(type(seconds) is int and seconds > 0, "positive timeout required")
        completion = c["completion_contract"]
        step_cap = completion.get("max_steps")
        args = [arg.partition("=")[2] if "=" in arg else (argv + [""])[i + 1]
                for i, arg in enumerate(argv) if arg.partition("=")[0] in ("--max_steps", "--max-steps")]
        if args or step_cap is not None:
            require(type(step_cap) is int and step_cap > 0 and args == [str(step_cap)],
                    "training command must bind the card's max_steps")
        minimum = completion.get("min_samples", 1)
        require(type(minimum) is int and minimum > 0, "invalid minimum sample count")
        seed = raw.get("seed")
        require((type(seed) is int and "{seed}" in argv) or
                (seed is None and c["seed_protocol"].get("na_reason") and "{seed}" not in argv), "bind the seed")
        per_card.setdefault(c["id"], []).append((seed, seconds))
        run_id = f"r{s['project_id'][:12]}-{batch_id}-{len(jobs) + 1}"
        jobs.append(dict(card_id=c["id"], claim_id=c["claim_id"], version=cards.card_revision(c),
                         argv=argv, seed=seed, seconds=seconds, id=run_id))
        if data.get("resume_from"):
            require(len(data["jobs"]) == 1 and "{checkpoint}" in argv, "resume one training job at a time")
            matrix.checkpoint(root, s, jobs[-1], data["resume_from"], snap, source, step_cap)
        if "paired" in raw:
            require(kind in FORMAL and "test" not in rule, "paired reports require a directional formal batch")
            jobs[-1]["paired"] = freeze_pair(root, scope, raw["paired"])
    require(jobs, "empty batch")
    for cid, items in per_card.items():
        c = index[cid]
        require(all(index[d]["status"] == "completed" for d in c["dependencies"]), "unmet dependency")
        seeds, times = zip(*items)
        sp = c["seed_protocol"]
        require(len(set(seeds)) == len(seeds) and (("seeds" not in sp or set(sp["seeds"]) == set(seeds))
                and ("n_seeds" not in sp or sp["n_seeds"] == len(seeds))), "seed coverage mismatch")
        b = c["budget"]
        require(not b.get("api_cost"), "unmetered paid API calls cannot be dispatched")
        require((gpu and b["gpu_hours"] * 3600 >= sum(times)) or (not gpu and b["gpu_hours"] == 0),
                "card GPU limit or target mismatch")
        require("wall_hours" not in b or b["wall_hours"] * 3600 >= sum(times), "card time limit exceeded")
    total = sum(j["seconds"] for j in jobs)
    spec = dict(id=batch_id, kind=kind, round=s["round"], gpu=gpu, split=split, jobs=jobs, data=source,
                interpreter=sys.executable, python_version=sys.version,
                snapshot=snap, cost=limits(dict(wall_seconds=total, gpu_seconds=total if gpu else 0)),
                context=digest([s["project_id"], s["round"], scope, s["protocol"],
                                s["artifacts"]["contract"], s["artifacts"]["inventory"]]))
    if idea:
        spec["idea"] = idea
    if fixed:
        spec.update(comparison=s["comparison"], comparison_idea=comparison.owner(s))
    if pilot_evaluator:
        spec["pilot_evaluator"] = pilot_evaluator
    policy = s.get("fallback_policy")
    if kind in TRIAL and policy and s["selected_idea"] in policy["order"]:
        spec["fallback_policy"] = policy["decision"]
    file_hash.finish()
    spec.update(dataset_hash=dataset_hash, data_identity=identity, units=units, checked_units=checked_units)
    comparison.check_development(s, spec)
    if s["protocol"].get("statistics"):
        require(ids and (kind in TRIAL or checked_units), "need independent unit IDs for automatic verification")
        spec.update(statistics=s["protocol"]["statistics"], metric=s["protocol"]["metric"])
    if ids:
        spec["unit_count"] = len(ids)
        spec["selection"] = freeze_selection(root, batch_id, ids)
    check_inputs(root, s, spec)
    return spec


def grant(root, s, spec, decision):
    require(covered(s, spec["cost"]), "insufficient authorized budget")
    require(fallback_covered(s, spec), "insufficient shared fallback trial budget")
    require(spec["kind"] in TRIAL or not s.get("pilot_only"), "only preliminary runs authorized")
    plan = check_inputs(root, s, spec)
    approval = {"approved_by": decision["source"], "approved_at": decision["time"], "decision": decision["id"]}
    batch = copy.deepcopy(spec)
    batch.update(status="approved", approval=approval, fingerprint=digest(spec))
    for c in plan["cards"]:
        if any(j["card_id"] == c["id"] for j in spec["jobs"]):
            c.update(status="approved", approval=approval)
    for j in batch["jobs"]:
        card = cards.execution_card(plan, j["card_id"])
        card.update(split=spec["split"], workflow=dict(project=s["project_id"], batch=batch["id"],
                    fingerprint=batch["fingerprint"], run_id=j["id"], gpu=spec["gpu"], seed=j["seed"],
                    data=spec["data"], source=spec["snapshot"]["sha256"], argv=j["argv"], timeout_seconds=j["seconds"]))
        if spec.get("idea"):
            card["workflow"]["idea"] = dict(spec["idea"], snapshot_sha256=spec["snapshot"]["sha256"])
        if spec.get("comparison"):
            card["workflow"]["comparison"] = dict(spec["comparison_idea"], version=spec["comparison"])
        if spec.get("units"):
            card["workflow"]["units"] = spec["units"]
        card["workflow"]["criterion"] = criterion(s["protocol"], j["claim_id"])
        card["workflow"]["unit"] = s["protocol"]["unit"]
        if "paired" in j:
            card["workflow"]["paired"] = j["paired"]
        name = f"runs/_batches/{batch['id']}/{j['id']}.json"
        path = local(root, name)
        require(not path.exists() or read(path) == card, "existing execution snapshot")
        write(path, card)
        j.update(status="pending", card=artifact(root, name))
    s["batches"].append(batch)
    s.update(stage="dispatch", grant=batch["fingerprint"], pending_decision=None)


def paths(job):
    return Path("runs") / job["card_id"] / job["id"]


def command(root, batch, job):
    replacements = {"{metrics}": str(root / paths(job) / "metrics.json"),
                    "{data}": str(local(root, batch["data"]["path"])), "{seed}": str(job["seed"]),
                    "{split}": batch["split"], "{output}": str(root / paths(job))}
    replacements["{checkpoint}"] = str(verify(root, job["inputs"][0])) if job.get("inputs") else "none"
    return [batch["interpreter"], *(replacements.get(arg, arg) for arg in job["argv"][1:])]


def receipt(root, batch, job):
    path = paths(job) / "run_manifest.json"
    result = read(local(root, path))
    require(result["run_id"] == job["id"] and result["experiment_id"] == job["card_id"]
            and result["card_sha256"] == job["card"]["sha256"]
            and result["command"] == command(root, batch, job)
            and result["configuration_identity"]["card_revision"] == job["version"]
            and result["code_identity"]["snapshot"] == batch["snapshot"], "receipt identity mismatch")
    if batch.get("idea"):
        require(result.get("idea") == dict(batch["idea"], snapshot_sha256=batch["snapshot"]["sha256"]),
                "receipt idea identity mismatch")
    if batch.get("comparison"):
        require(result.get("comparison") == dict(batch["comparison_idea"], version=batch["comparison"]),
                "receipt comparison identity mismatch")
    return result


def manifest_errors(root, result, file_hash):
    # A retained older experiment-run can still perform full checks without digest reuse.
    options = {"file_hash": file_hash} if "file_hash" in inspect.signature(runner.validate_manifest).parameters else {}
    return runner.validate_manifest(result, check_files=True, base=root, **options)


def validate_result(root, batch, job, result, file_hash=None):
    file_hash = file_hash or verification_hash()
    require(type(result["exit_code"]) is int and result["exit_code"] == 0 and result["timed_out"] is False,
            f"child exit {result['exit_code']}")
    verify(root, batch["data"], file_hash)
    errors = manifest_errors(root, result, file_hash)
    require(not errors and result["manifest_completeness"] == "COMPLETE", f"incomplete receipt: {errors}")
    name = (paths(job) / "metrics.json").as_posix()
    obj = read(local(root, name))
    require(any(a["path"] == name and a["kind"] == "metrics" for a in result["artifacts"]), "unregistered output")
    require(obj["split"] == batch["split"] and type(obj["n"]) is int and obj["n"] > 0
            and type(obj.get("seed")) is type(job["seed"]) and obj.get("seed") == job["seed"],
            "wrong split, seed or sample count")
    stats.check(root, batch, obj)
    card = read(verify(root, job["card"], file_hash))
    if job.get("paired"):
        require(job["paired"] == card["workflow"]["paired"], "paired plan changed")
        for entry in pair_files(job["paired"]):
            verify(root, entry, file_hash)
        for arm in ("baseline", "candidate"):
            raw = (paths(job) / (arm + ".csv")).as_posix()
            require(any(a["path"] == raw and a["kind"] == "metrics" for a in result["artifacts"]),
                    "missing registered paired results")
    completion = card["completion_contract"]
    require(obj["n"] >= completion.get("min_samples", 1), "too few samples")
    if "max_steps" in completion:
        steps = obj.get("completed_steps")
        require(type(steps) is int and job.get("resume_step", 0) < steps <= completion["max_steps"], "invalid training steps")
    for key in card["metrics"]:
        metric(obj, key)
    return dict(path=name, sha256=file_hash(local(root, name)))


def reconcile(root, s):
    if not s["batches"] or s["batches"][-1]["status"] != "running":
        return
    batch = s["batches"][-1]
    deadline = s["scope"].get("deadline_epoch")
    for job in batch["jobs"]:
        if (not batch["gpu"] and job["status"] == "pending" and deadline is not None
                and deadline - time.time() < 1):
            # The local worker claims under this same lock before creating output.
            if local(root, paths(job)).exists() or local(root, f"runs/_runtime/{job['id']}").exists():
                job["runtime"] = "unknown"
            else:
                job.update(status="cancelled", reason="deadline before launch")
                settle(s, batch, job, 0)
        if job["status"] != "started":
            continue
        name = paths(job) / "run_manifest.json"
        if not local(root, name).is_file():
            state = local(root, f"runs/_runtime/{job['id']}/state.json")
            job["runtime"] = "unknown"
            if state.exists():
                info = read(state)
                if (os.name == "posix" and info.get("status") == "running"
                        and type(info.get("pid")) is int and info["pid"] > 0):
                    try:
                        os.kill(info["pid"], 0)
                    except ProcessLookupError:
                        job["runtime"] = "interrupted"
                    except PermissionError:
                        job["runtime"] = "orphaned"
                    else:
                        job["runtime"] = "running"
            continue
        if batch["gpu"]:
            exit_file = local(root, f"runs/_batches/{batch['id']}/{job['id']}.exit")
            if not exit_file.is_file():
                job["runtime"] = "unknown"
                continue
        try:
            result = receipt(root, batch, job)
        except (OSError, ValueError, KeyError, TypeError):
            job.update(runtime="unknown", reason="invalid receipt: reconcile before resubmission")
            continue
        job.pop("runtime", None)
        job["manifest"] = artifact(root, name.as_posix())
        duration = result["duration_seconds"]
        require(type(duration) in (float, int) and 0 <= duration < math.inf, "invalid duration")
        try:
            if batch["gpu"]:
                require(exit_file.read_text().strip() == "0", "strict queue worker failed")
            job["metrics"] = validate_result(root, batch, job, result)
            job["status"] = "success"
        except (ValueError, TypeError, KeyError, OSError) as exc:
            job.update(status="failed", reason=str(exc))
        settle(s, batch, job, duration)
    if all(j["status"] in ("success", "failed", "cancelled") for j in batch["jobs"]):
        passed = all(j["status"] == "success" for j in batch["jobs"])
        batch["status"] = "success" if passed else "failed"
        s.update(stage="verify" if batch["kind"] in TRIAL else "audit", grant=None)
        if batch["kind"] in FORMAL:
            s.update(writable={}, sufficient=False)
        log(s, "run", "system", batch["status"], batch["id"], batch["fingerprint"],
            f"[运行卡](runs/_batches/{batch['id']}/)")


def settle(s, batch, job, duration):
    job["duration_seconds"] = duration
    for k in ("wall_seconds", "gpu_seconds") if batch["gpu"] else ("wall_seconds",):
        s["budget"]["reserved"][k] -= job["seconds"]
        s["budget"]["consumed"][k] += duration


def cancel_pending(s, batch):
    for j in batch["jobs"]:
        if j["status"] == "pending" and j.get("runtime") != "unknown":
            if batch["status"] == "running":
                settle(s, batch, j, 0)
            j["status"] = "cancelled"


def active(root, s, bid):
    check_action(s, "dispatch")
    b = s["batches"][-1]
    require(b["id"] == bid and b["fingerprint"] == s["grant"], "wrong batch")
    require(b["interpreter"] == sys.executable and b["python_version"] == sys.version,
            "Python runtime changed; use the approved environment")
    check_inputs(root, s, b)
    for j in b["jobs"]:
        verify(root, j["card"])
    return b


def worker(root, bid, run_id):
    with locked(root) as s:
        b = active(root, s, bid)
        j = next((item for item in b["jobs"] if item["id"] == run_id), None)
        require(b["status"] == "running" and j and j["status"] == "pending", "already claimed or not reserved")
        timeout = j["seconds"]
        if "deadline_epoch" in s["scope"]:
            timeout = min(timeout, int(s["scope"]["deadline_epoch"] - time.time()))
        if b["gpu"]:
            require(socket.gethostname() == s["scope"]["host"]
                    and int(os.environ["CUDA_VISIBLE_DEVICES"]) in s["scope"]["gpus"], "GPU outside grant")
            if os.environ.get("CONDA_PREFIX"):
                require(Path(sys.prefix).resolve() == Path(os.environ["CONDA_PREFIX"]).resolve(),
                        "activate the approved Python environment before dispatch")
            timeout = min(timeout, int(b["deadline"] - time.time()))
        require(timeout > 0 and not local(root, paths(j)).exists(), "deadline or previous output")
        if b["gpu"] and b.get("queue_seconds"):
            require(time.time() < b["queued_epoch"] + b["queue_seconds"], "queue time exhausted")
        j.update(status="started", started=now(), wait_seconds=max(0, time.time()-b.get("queued_epoch", time.time())))
        args = Namespace(command=command(root, b, j), card=j["card"]["path"], run_root="runs", run_id=run_id,
                         runtime_root="runs/_runtime", timeout_seconds=timeout, code_dir=b["snapshot"]["path"],
                         config_dir=None, metric_file=[(paths(j) / "metrics.json").as_posix()], artifact=[],
                         stop_file=f"runs/_batches/{bid}/CANCEL")
        if j.get("paired"):
            args.metric_file.extend((paths(j) / (arm + ".csv")).as_posix() for arm in ("baseline", "candidate"))
            args.artifact = [entry["path"] for entry in pair_files(j["paired"])]
        if s.get("mandate"):
            from workflow_sandbox import isolate
            isolate(root, b, j, args, paths(j))
    # Only the process holding the recorded claim reaches this call. The runtime manages the process tree.
    require(Path.cwd().resolve() == root, "run worker from project root")
    with redirect_stdout(io.StringIO()):
        runner.do_run(args, frozen=b["snapshot"])
    if b["gpu"]:
        # The outer queue writes its exit receipt only after this worker exits.
        validate_result(root, b, j, receipt(root, b, j))
        return True
    with locked(root) as s:
        reconcile(root, s)
        return next(j for b in s["batches"] if b["id"] == bid
                    for j in b["jobs"] if j["id"] == run_id)["status"] == "success"


def gpu_manifest(root, s, b):
    import queue_manager
    jobs = []
    for j in b["jobs"]:
        argv = [sys.executable, str(SCRIPTS / "workflow.py"), "_run", "--project", str(root),
                "--batch", b["id"], "--run-id", j["id"]]
        jobs.append({"id": j["id"], "cmd": shlex.join(argv),
                     "expected_output": (paths(j) / "run_manifest.json").as_posix()})
    scope = s["scope"]
    manifest = dict(project=s["project_id"], fingerprint=b["fingerprint"], strict=True, cwd=str(root),
                    conda=scope["conda"], gpus=scope["gpus"], max_parallel=scope.get("concurrency", 1),
                    deadline_epoch=b["deadline"], stop_file=str(root / "runs/_batches" / b["id"] / "STOP"),
                    pause_file=str(root / "runs/_batches" / b["id"] / "PAUSE"),
                    phases=[{"name": b["id"], "jobs": jobs}])
    errors, _ = queue_manager.validate_manifest(manifest)
    require(not errors, str(errors))
    return manifest


def dispatch(root, bid, revision=None):
    import subprocess
    with locked(root, revision) as s:
        reconcile(root, s)
        if s["batches"] and s["batches"][-1]["id"] == bid and s["batches"][-1]["status"] in ("success", "failed"):
            return
        b = active(root, s, bid)
        folder = root / "runs/_batches" / bid
        if b["status"] == "approved":
            require(covered(s, b["cost"]), "budget exhausted")
            require(fallback_covered(s, b), "shared fallback trial budget exhausted")
            for key in UNITS:
                s["budget"]["reserved"][key] += b["cost"][key]
            wait = s["scope"].get("queue_seconds", 0) if b["gpu"] else 0
            require(type(wait) is int and wait >= 0, "invalid queue allowance")
            b.update(status="running", queued_epoch=time.time(), queue_seconds=wait,
                     deadline=int(time.time()) + wait + b["cost"]["wall_seconds"])
            if "deadline_epoch" in s["scope"]:
                b["deadline"] = min(b["deadline"], s["scope"]["deadline_epoch"])
            s["stage"] = "running"
            if b["gpu"]:
                write(folder / "manifest.json", gpu_manifest(root, s, b))
                b["queue"] = artifact(root, f"runs/_batches/{bid}/manifest.json")
        if b["gpu"]:
            require(socket.gethostname() == s["scope"]["host"], "wrong GPU host")
            path = verify(root, b["queue"])
            manifest = read(path)
            require(manifest == gpu_manifest(root, s, b), "queue manifest changed")
        elif any(j["status"] == "started" or j.get("runtime") == "unknown" for j in b["jobs"]):
            return
    if b["gpu"]:
        import fcntl
        import queue_manager
        args = Namespace(manifest=str(path), state=str(folder / "queue_state.json"), poll=5)
        with open(args.state + ".lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with redirect_stdout(io.StringIO()):
                queue_manager.run_queue(args, manifest, str(folder))
        with locked(root) as s:
            current = s["batches"][-1]
            require(current["id"] == bid, "queue changed during reconciliation")
            states = {r["id"]: r for r in read(Path(args.state))["jobs"]}
            for j in current["jobs"]:
                if j["status"] == "pending" and states[j["id"]]["status"] == "stuck":
                    j.update(status="failed", reason=states[j["id"]]["error"])
                    settle(s, current, j, 0)
            reconcile(root, s)
        return
    for j in b["jobs"]:
        if j["status"] != "pending":
            continue
        with locked(root) as current:
            if current["status"] != "active" or current["stage"] != "running":
                break
        result = subprocess.run([sys.executable, str(SCRIPTS / "workflow.py"), "_run", "--project", str(root),
                                 "--batch", bid, "--run-id", j["id"]], cwd=root, stdin=subprocess.DEVNULL,
                                capture_output=True, text=True)
        if result.returncode:
            with locked(root) as current:
                reconcile(root, current)
                job = next(x for x in current["batches"][-1]["jobs"] if x["id"] == j["id"])
                if job["status"] not in ("failed", "cancelled"):
                    raise ValueError(result.stderr or "launch unresolved; check runtime before resuming")
                cancel_pending(current, current["batches"][-1])
                reconcile(root, current)
            break


def formal_sources(root, s, file_hash=None):
    file_hash = file_hash or verification_hash()
    registered = {}
    for b in s["batches"]:
        if b.get("selection") and b["status"] == "success":
            verify(root, b["selection"], file_hash)
        if b["round"] != s["round"] or b["status"] not in ("success", "failed"):
            continue
        if b["kind"] in TRIAL and b["status"] != "success":
            continue
        verify(root, b["data"], file_hash)
        if b.get("units"):
            verify(root, b["units"], file_hash)
        if b["kind"] not in FORMAL:
            continue
        checked = b.get("checked_units", False)
        if "data_identity" not in b:
            identity, ids = dataset(root, b["data"], b.get("units"), file_hash)
            trials = [prior for prior in s["batches"] if prior["kind"] in TRIAL and prior["status"] == "success"]
            checked = independent(root, trials, identity, ids, file_hash)
        for j in b["jobs"]:
            if j["status"] != "success":
                continue
            if j.get("paired"):
                paired_tool()
            if b["gpu"]:
                exit_file = local(root, f"runs/_batches/{b['id']}/{j['id']}.exit")
                require(exit_file.read_text().strip() == "0", "strict queue exit changed")
            verify(root, j["manifest"], file_hash)
            result = receipt(root, b, j)
            metrics = validate_result(root, b, j, result, file_hash)
            require(metrics == j["metrics"], "raw metrics changed; re-audit")
            card = read(verify(root, j["card"], file_hash))
            require(card["paper_evidence_eligible"] is True, "preliminary result")
            rule = criterion(s["protocol"], j["claim_id"])
            require(card["workflow"].get("criterion", rule) == rule, "formal criterion changed")
            registered.setdefault(j["claim_id"], {})[metrics["path"]] = dict(
                seed=j["seed"], card=j["card_id"], metrics=card["metrics"], manifest=j["manifest"]["path"],
                paired=bool(j.get("paired")), checked_units=checked, criterion=rule,
                data=b["data"], split=b["split"], seed_protocol=card["seed_protocol"], sha256=metrics["sha256"])
    for entry in s.get("imports", []):
        result = read(verify(root, entry, file_hash))
        if result.get("schema_version") == "1.1":
            card = read(verify(root, dict(path=result["card_path"], sha256=result["card_sha256"]), file_hash))
            source = card["workflow"]["data"]
            if card["workflow"].get("paired"):
                paired_tool()
                for ref in pair_files(card["workflow"]["paired"]):
                    verify(root, ref, file_hash)
            if card["workflow"].get("units"):
                verify(root, card["workflow"]["units"], file_hash)
            verify(root, source, file_hash)
        for name in [result["environment_path"], *(a["path"] for a in result["artifacts"])]:
            local(root, name)
        errors = manifest_errors(root, result, file_hash)
        require(not errors and result["exit_code"] == 0 and result["timed_out"] is False
                and result["manifest_completeness"] == "COMPLETE", "incomplete imported run")
        card = read(verify(root, dict(path=result["card_path"], sha256=result["card_sha256"]), file_hash))
        require(not runner.check_card(card) and card["paper_evidence_eligible"] is True
                and result["experiment_id"] == card["experiment_id"]
                and result["configuration_identity"]["card_revision"] == card["card_revision"], "invalid import")
        if result["schema_version"] == "1.1":
            provenance = card["workflow"]
            require(provenance["source"] == result["code_identity"]["snapshot"]["sha256"]
                    and provenance["run_id"] == result["run_id"], "import provenance mismatch")
        for a in result["artifacts"]:
            if a["kind"] == "metrics":
                binding = card.get("workflow", {})
                if binding.get("paired") and Path(a["path"]).name != "metrics.json":
                    continue
                verify(root, a, file_hash)
                registered.setdefault(card["claim_id"], {})[a["path"]] = dict(
                    seed=binding.get("seed", result["run_id"]), card=result["experiment_id"],
                    metrics=card["metrics"], manifest=entry["path"],
                    paired=bool(binding.get("paired")), criterion=binding.get("criterion"), imported=True,
                    data=binding.get("data"), split=card.get("split"), seed_protocol=card.get("seed_protocol", {}),
                    unit=binding.get("unit", "unknown"),
                    sha256=a["sha256"])
    file_hash.finish()
    return registered
