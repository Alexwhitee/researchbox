"""Pure policy checks and evidence handoffs for a continuous research project."""
from __future__ import annotations

import csv
import io
import math
from pathlib import Path
import subprocess
import sys
import time

from workflow_claims import check_quantities, check_meaning
from workflow_evidence import evaluate as evaluate, metric, rows, verify_evidence
from workflow_state import artifact, local, read, require, verify

SCRIPTS = Path(__file__).resolve().parent
SKILLS = SCRIPTS.parents[1]


def tool_dir(name):
    return SKILLS / name / "scripts"


def integrity_tool():
    target = tool_dir("integrity-audit") / "integrity_tools.py"
    if not target.is_file() and SKILLS.name == "skills" and SKILLS.parent.name == "research":
        target = SKILLS.parents[1] / "paper/skills/integrity-audit/scripts/integrity_tools.py"
    return target


# An installed skill tree has the same sibling layout as the source tree.
CONTRACTS = SCRIPTS / "contracts"
if not CONTRACTS.is_dir() and SKILLS.name == "skills" and SKILLS.parent.name == "research":
    CONTRACTS = SKILLS.parents[1] / "contracts"
sys.path[:0] = [str(CONTRACTS)] + [str(tool_dir(name)) for name in
    ("experiment-plan", "experiment-run", "experiment-queue", "research-idea", "result-to-claim", "result-audit")]

UNITS = ("wall_seconds", "gpu_seconds", "api_cost")


def limits(values):
    require(isinstance(values, dict) and not set(values).difference(UNITS), "use wall_seconds, gpu_seconds, api_cost")
    for v in values.values():
        require(type(v) in (int, float) and 0 <= v < math.inf, "invalid budget")
    return {k: values.get(k, 0) for k in UNITS}


def remaining(s):
    b = s["budget"]
    return {k: b["limits"][k] - b["consumed"][k] - b["reserved"][k] for k in UNITS}


def covered(s, cost):
    deadline = s["scope"].get("deadline_epoch")
    return ((deadline is None or time.time() + cost["wall_seconds"] <= deadline)
            and all(remaining(s)[k] >= n for k, n in cost.items()))


def scope_check(scope):
    require(isinstance(scope, dict), "missing scope")
    for k in ("data", "commands", "forbid"):
        values = scope.get(k, [])
        require(isinstance(values, list) and all(isinstance(v, str) and v for v in values), f"invalid scope.{k}")
    gpus = scope.get("gpus", [])
    require(isinstance(gpus, list) and all(type(g) is int and g >= 0 for g in gpus)
            and len(set(gpus)) == len(gpus), "invalid GPU scope")
    n = scope.get("concurrency", 1)
    require(type(n) is int and n >= 1, "invalid concurrency")
    if "deadline_epoch" in scope:
        require(type(scope["deadline_epoch"]) is int and scope["deadline_epoch"] > 0, "invalid deadline")
    return scope


def check_action(s, action):
    require(s["status"] == "active" and not s["pending_decision"], "paused or waiting for a decision")
    require(action not in s["scope"].get("forbid", []), f"{action} forbidden")
    if action in ("implement", "worktree", "setup", "repair"):
        require(s["stage"] in ("implement", "trial", "pilot") and s.get("implementation"),
                "implementation outside G2 scope")
        if action != "implement":
            require(s["scope"].get(action) is True, f"{action} outside scope")
    elif action == "dispatch":
        require(s["stage"] in ("dispatch", "running") and s.get("grant"), "no approved batch")
    elif action == "write":
        require(s["stage"] == "write" and s.get("writable"), "no writing decision")
    elif action in ("smoke", "pilot", "trial", "full", "supplement"):
        check_action(s, "dispatch")
        kind = s["batches"][-1]["kind"]
        require(kind == action or (kind == "trial" and action in ("smoke", "pilot")), "wrong batch purpose")
    else:
        require(action in ("survey", "plan"), "unknown action")
        if action == "plan":
            require(s["stage"] == "plan", "confirm research direction before planning")


def verify_idea(root, s):
    import idea_run
    import check_idea_report
    run = local(root, s["idea_dir"])
    report = verify(root, s["artifacts"]["idea_report"]).read_text(encoding="utf-8")
    errors, _ = check_idea_report.check(report, run)
    result = idea_run.apply(run, "status", {})
    meta, _ = check_idea_report.split_frontmatter(report)
    require(not errors and meta and meta.get("claim_eligible") == "true" and meta["outcome"] == "recommended"
            and result["claim_eligible"] and s["selected_idea"] in result["selected"],
            f"idea not eligible for claims: {errors or result['next']}")


def contract(root, s):
    import ledger_map
    rows = ledger_map.parse_contract(verify(root, s["artifacts"]["contract"]))
    errors, _ = ledger_map.validate_claims(rows)
    require(not errors, f"invalid contract: {errors}")
    return {row["id"]: row for row in rows}


def protocol(data):
    for k in ("baseline", "metric", "unit", "rationale", "uncertainty", "alternative", "inconclusive"):
        require(isinstance(data.get(k), str) and data[k].strip(), f"missing pilot protocol: {k}")
    require(data.get("scale", "raw") in ("raw", "fraction"), "unknown metric scale")
    require(data.get("direction") in ("higher", "lower"), "specify metric direction")
    for key in ("min_delta", "stop_delta"):
        require(type(data.get(key)) in (int, float) and math.isfinite(data[key]), "invalid effect threshold")
    require(data["min_delta"] > data["stop_delta"], "overlapping pilot thresholds")
    if "statistics" in data:
        import workflow_statistics
        workflow_statistics.validate(data["statistics"])
    rules = data.get("formal", {})
    require(isinstance(rules, dict), "formal criteria must be keyed by claim")
    for rule in rules.values():
        require(isinstance(rule, dict) and isinstance(rule.get("metric"), str) and rule["metric"].strip(),
                "formal criterion needs a registered metric")
        test = rule.get("test")
        require(test in ("estimate", "at_most", "at_least"), "unknown formal criterion")
        if test != "estimate":
            require(type(rule.get("limit")) in (int, float) and math.isfinite(rule["limit"]),
                    "finite formal limit required")
    return data


def validate_trial(root, s, batch, data):
    """The host reviews confounding and uncertainty. Recompute the directional effect here."""
    p = s["protocol"]
    require(all(j["status"] == "success" for j in batch["jobs"]), "failed trial")
    require(all(data.get(k) is True for k in ("real_input", "recomputed", "split_verified", "no_leakage")),
            "smoke checks incomplete")
    if batch["kind"] == "smoke":
        return "smoke"
    require(data.get("fair") is True and all(data.get(k) for k in ("uncertainty", "failures", "alternative")),
            "missing baseline, uncertainty, failures or counter-explanation")
    deltas = []
    for job in batch["jobs"]:
        obj = read(verify(root, job["metrics"]))
        measured = metric(obj, p["metric"])
        baseline = metric(obj, "baseline")
        deltas.append((measured - baseline) * (1 if p["direction"] == "higher" else -1))
    if max(deltas) <= p["stop_delta"] or data["verdict"] == "reject":
        return "reject"
    if min(deltas) >= p["min_delta"] and data["verdict"] == "support":
        return "support"
    return "inconclusive"


def check_writing(root, s):
    check_action(s, "write")
    verify_evidence(root, s)


def changed_locations(root, s, claims):
    """Keep references to affected passages. The text stays in the manuscript ledger."""
    try:
        import ledger_map
    except ImportError:
        return ["缺少合同工具，请逐处复核稿件和图表。"]
    if "ms_ledger" not in s["artifacts"]:
        return ["请复核学位论文章节和图表。"]
    args = [str(verify(root, s["artifacts"][k])) for k in ("ms_ledger", "links")]
    if "visual_links" in s["artifacts"]:
        args += ["--visual-links", str(verify(root, s["artifacts"]["visual_links"]))]
    locations = []
    for cid in claims:
        result = subprocess.run([sys.executable, ledger_map.__file__, "impact", cid, *args],
                                text=True, capture_output=True)
        if result.returncode:
            locations.append(f"- {cid} 稿件缺少有效的文件或行号映射，请逐处复核。")
        for line in result.stdout.splitlines():
            if line.startswith("manuscript "):
                line = " ".join(line.split(" ", 3)[:3])
            locations.append(f"- {cid} {line}")
    return locations


def evidence_target(root, pointer):
    import claim_ledger
    path, key, line = claim_ledger.split_pointer(pointer)
    return local(root, path), key, line


def finish_draft(root, s, data):
    import ledger_map
    check_writing(root, s)
    draft = local(root, data["draft"])
    content = draft.read_text(encoding="utf-8")
    require(content.strip() and data.get("integrity_checked") is True
            and data.get("citations_checked") is True and data.get("statistics_checked") is True,
            "complete integrity, citation and statistics checks first")
    if s["paper"] != "thesis":
        ms, links = [local(root, data[k]) for k in ("ms_ledger", "links")]
        ledger = verify(root, s["artifacts"]["ledger"])
        tool = integrity_tool()
        require(tool.is_file(), "install the paper pack for integrity-audit")
        manuscript = rows(ms)
        for row in manuscript:
            if row.get("source_file"):
                local(root, row["source_file"])
        for args in (["validate", str(ms), "--require-complete", "--source-dir", str(root)],
                     ["extract", str(draft)]):
            result = subprocess.run([sys.executable, "-I", str(tool), *args], text=True, capture_output=True)
            require(result.returncode == 0, result.stdout + result.stderr)
        candidates = list(csv.DictReader(io.StringIO(result.stdout)))
        audited = {(r["line"], r["text"]) for r in manuscript if r["verdict"]}
        sentences = {(r["line"], r["text"]) for r in candidates}
        sentences.update((str(i), line.strip()) for i, line in enumerate(content.splitlines(), 1))
        for row in candidates:
            if row["high_impact"] == "Y" or "strength" in row["kind"]:
                require((row["line"], row["text"]) in audited, f"unaudited manuscript line {row['line']}")
        result = subprocess.run([sys.executable, ledger_map.__file__, "check-links", str(ms), str(links),
                                 str(ledger)], capture_output=True, text=True)
        require(result.returncode == 0, result.stdout + result.stderr)
        mapping = {r["ms_claim_id"]: r["claim_ref"] for r in rows(links)}
        supported = set()
        for row in manuscript:
            require(row["verdict"] not in ("unsupported", "cannot-check") or row["high_impact"] != "Y",
                    "remove or qualify unsupported high-impact statements")
            if row["verdict"].lower() not in ("supported", "partial"):
                continue
            cid = mapping.get(row["claim_id"])
            if not cid and row["read_scope"] != "own-results":
                continue
            require(cid in s["writable"] and row["text"].strip() and (row["line"], row["text"].strip()) in sentences
                    and row["file"] in (draft.name, data["draft"]),
                    "manuscript sentence must be linked and present at the cited line in draft")
            item = s["writable"][cid]
            target = evidence_target(root, item["pointer"])
            require(evidence_target(root, row["evidence_pointer"]) == target
                    and local(root, row["source_file"]) == target[0], "manuscript cites a different result")
            check_quantities(row["text"], item["effect"])
            if item["restricted"]:
                require(" ".join(row["text"].split()).rstrip(".。") == " ".join(item["wording"].split()).rstrip(".。"),
                        "use the exact restricted wording")
            check_meaning(row["text"], item["effect"])
            supported.add(cid)
        require(supported, "no supported results in draft")
        if s["sufficient"]:
            require({r["claim_id"] for r in s["findings"] if r["primary"]} <= supported,
                    "link all required primary claims")
        for k in ("ms_ledger", "links"):
            s["artifacts"][k] = artifact(root, data[k])
        s["artifacts"].pop("visual_links", None)
        if data.get("visual_links"):
            s["artifacts"]["visual_links"] = artifact(root, data["visual_links"])
    s["artifacts"]["draft"] = artifact(root, data["draft"])
