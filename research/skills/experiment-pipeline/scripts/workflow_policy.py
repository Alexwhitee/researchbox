"""Pure policy checks and evidence handoffs for a continuous research project."""
from __future__ import annotations

import csv
import io
import math
from pathlib import Path
import subprocess
import sys
import time

from workflow_claims import check_quantities
from workflow_state import artifact, local, read, require, verification_hash, verify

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


def metric(obj, key):
    for name in key.split("."):
        obj = obj[name]
    require(type(obj) in (int, float) and math.isfinite(obj), f"missing finite scalar {key}")
    return obj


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


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def comparison_inputs(root, obj, registered, key):
    from comparison_audit import compare
    require(obj.get("spec"), "rerun comparison with its original specification")
    path = local(root, obj["spec"])
    require(compare(path, root) == obj, "comparison differs from fresh recomputation")
    spec = read(path)
    mode = obj["metric"]
    allowed = {"accuracy": ("candidate_accuracy", "delta_percentage_points"),
               "median": ("candidate_median", "candidate_over_baseline")}
    require(key in allowed[mode], "comparison must cite the candidate or the contrast")
    if spec.get("schema_version") == "1.1" and "run_id" in spec:
        used = {p for p, meta in registered.items() if meta["paired"] and meta["manifest"] == obj["spec"]}
        require(len(used) == 1, "comparison must bind the registered paired job")
    else:
        used = set()
        for arm in ("baseline", "candidate"):
            raw = local(root, spec[arm]["results"]).relative_to(root).as_posix()
            require(raw in registered and not registered[raw]["paired"]
                    and local(root, registered[raw]["manifest"]) == local(root, spec[arm]["manifest"]),
                    "comparison arm is not a registered result")
            used.add(raw)
        require(len(used) == 2, "comparison requires distinct results")
    return used, (obj["metrics"]["candidate_" + mode], obj["metrics"]["baseline_" + mode], mode)


def formal_effect(root, registered, used, key, pair):
    """Apply the pre-run criterion, never a threshold supplied by the analysis event."""
    rules = [registered[p]["criterion"] for p in sorted(used)]
    rule = rules[0]
    if not rule or not all(other == rule for other in rules):
        return None
    if "test" in rule:
        # In particular, never average confidence bounds across seeds.
        if pair is not None or key != rule["metric"] or len(used) != 1:
            return None
        value = metric(read(local(root, next(iter(used)))), key)
        test = rule["test"]
        passed = ((test == "at_most" and value <= rule["limit"])
                  or (test == "at_least" and value >= rule["limit"]))
        return dict(rule, value=value, passed=passed)
    primary, direction = rule["metric"], rule["direction"]
    if direction not in ("higher", "lower"):
        return None
    fraction = rule.get("fraction", False)
    if pair is not None:
        fraction = pair[2] == "accuracy"
        pair = pair[:2]
    if pair is None:
        if key != primary:
            return None
        raw = [read(local(root, path)) for path in sorted(used)]
        if any("baseline" not in obj for obj in raw):
            return None
        pair = tuple(math.fsum(metric(obj, k) for obj in raw) / len(raw) for k in (key, "baseline"))
    measured, baseline = pair
    delta = (measured - baseline) * (1 if direction == "higher" else -1)
    require(math.isfinite(delta), "non-finite formal effect")
    return dict(candidate=measured, baseline=baseline, direction=direction, delta=delta, fraction=fraction, passed=delta > 0)


def coverage_conflicts(root, registered, used, key):
    """Keep contrary outcomes even when the current ledger cites only a successful supplement."""
    groups = {}
    for path, meta in registered.items():
        groups.setdefault(meta["card"], set()).add(path)
    conflicts = []
    for card, paths in groups.items():
        if paths <= used and len(groups) == 1:
            continue
        if any(registered[p]["paired"] for p in paths):
            if paths <= used:
                continue
            conflicts.append(f"{card} 的配对报告未纳入本次比较")
            continue
        prior = formal_effect(root, registered, paths, key, None)
        if prior is None:
            conflicts.append(f"{card} 缺少同口径判据")
        elif not prior["passed"]:
            value = prior.get("delta", prior.get("value"))
            conflicts.append(f"{card} 未通过判据（{value:g}）")
    return conflicts


def evaluate(root, s, data):
    import claim_ledger
    import ledger_map
    contract_path = verify(root, s["artifacts"]["contract"])
    claims = contract(root, s)
    ledger = local(root, data["ledger"])
    require(getattr(ledger_map, "GATE_VERSION", None) == 3, "incompatible ledger_map: update the workflow contracts")
    records = [ledger_map.normalize_row(row) for row in rows(ledger)]
    errors, warnings = claim_ledger.validate(records, root, precise=True)
    require(not errors, f"invalid evidence: {errors}")
    table = ledger_map.gate_rows(contract_path, ledger)
    require(not table["orphans"], "claim outside the current paper contract")
    by_id = {r["claim_id"]: r for r in records}
    from workflow_runs import formal_sources
    sources = formal_sources(root, s)
    audit = artifact(root, data["audit"])
    require(verify(root, audit).stat().st_size > 0, "empty audit report")
    s["artifacts"].update(ledger=artifact(root, data["ledger"]), audit=audit)
    writable, primary, checked = {}, set(), set()
    evidence = []
    limitations = []
    for cid, claim in by_id.items():
        if cid in claims:
            require(" ".join(claim["claim"].split()) == " ".join(claims[cid]["statement"].split()),
                    f"{cid}: ledger statement differs from contract; use revision to narrow it")
        notes = [label + claim[key] for key, label in (("does_not_support", "不支持的范围为 "),
                                                       ("missing_evidence", "缺口为 ")) if claim[key]]
        if notes:
            limitations.append(f"- {cid} " + "。".join(notes) + "。")
    for row in table["claims"]:
        cid = row["claim_id"]
        if row["primary"]:
            primary.add(cid)
        if row["status"] not in ("open", "restricted"):
            continue
        claim = by_id[cid]
        proof = data.get("checks", {}).get(cid, {})
        if not all(proof.get(k) is True for k in
                ("recomputed", "fair", "independent", "uncertainty", "alternatives")):
            continue
        name, key, _ = claim_ledger.split_pointer(claim["evidence_pointer"])
        pointer = artifact(root, name)
        obj = read(verify(root, pointer))
        registered = sources.get(cid, {})
        pair = None
        if obj.get("format") == "researchbox-comparison-v1":
            used, pair = comparison_inputs(root, obj, registered, key)
            evidence.extend(artifact(root, p) for p in obj["sources"])
        else:
            used = {name}
            if name not in registered:
                # Aggregate across seeds only from the registered scalar metric of each run.
                used = set(proof.get("mean_of", []))
                require(used and used <= set(registered), "unregistered or preliminary evidence")
                values = [metric(read(local(root, path)), key) for path in used]
                require(math.isclose(metric(obj, key), math.fsum(values) / len(values)), "wrong seed mean")
            require(all(key in registered[path]["metrics"] for path in used), "metric outside the frozen card")
            require(not any(registered[p]["paired"] for p in used), "paired job requires a comparison report")
        seeds = {registered[p]["seed"] for p in used}
        require(0 < int(claim["n_seeds"] or 0) == len(seeds), "seed count differs from verified coverage")
        for batch in s["batches"]:
            if batch["round"] != s["round"] or batch["kind"] not in ("full", "supplement"):
                continue
            for card in {j["card_id"] for j in batch["jobs"] if j.get("metrics", {}).get("path") in used}:
                jobs = [j for j in batch["jobs"] if j["card_id"] == card]
                if not all(j.get("metrics", {}).get("path") in used for j in jobs):
                    require(row["status"] == "restricted" and proof.get("coverage_limit"),
                            "incomplete seed coverage needs a limited conclusion and explicit scope")
                    limitations.append(f"- {cid} {proof['coverage_limit']}")
        effect = formal_effect(root, registered, used, key, pair)
        if effect is None:
            warnings.append(f"{cid}: 无法复核预定指标、基线或正式判据，暂不可写。")
            continue
        if effect.get("test") == "estimate":
            evidence.append(pointer)
            limitations.append(f"- {cid} 仅报告观测值 {key} = {effect['value']:g}（{name}），不能据此确认比较性论断。")
            continue
        if not effect["passed"]:
            detail = f"向好差值 {effect['delta']:g}" if "delta" in effect else f"{key} = {effect['value']:g}"
            warnings.append(f"{cid}: {detail}，未通过正式判据。请记录负结果或证据不足。")
            continue
        if any(not registered[p].get("checked_units") and not registered[p]["paired"] for p in used):
            limitations.append(f"- {cid} 缺少完整的样本标识，独立性仅由宿主审查，程序未核实。")
        conflicts = coverage_conflicts(root, registered, used, key)
        if conflicts:
            limitations.append(f"- {cid} " + "；".join(conflicts))
            if not (claim["verdict"] == "partial" and row["revision"].strip() != claim["claim"].strip()
                    and isinstance(proof.get("coverage_limit"), str) and proof["coverage_limit"].strip()):
                warnings.append(f"{cid}: 正式结果不一致，需限定结论并说明适用范围。")
                continue
            limitations.append(f"- {cid} {proof['coverage_limit']}")
        evidence.append(pointer)
        if any(w.startswith(cid + ":") for w in warnings) and not proof.get("warning_resolution"):
            continue
        narrow = row["status"] == "restricted"
        wording = row["revision"] if narrow else claim["claim"]
        if not wording:
            continue
        writable[cid] = {"wording": wording, "restricted": narrow, "pointer": claim["evidence_pointer"],
                         "effect": effect}
        if proof.get("minimum_met") is True and proof.get("valuable") is True:
            checked.add(cid)
    for item in table["claims"]:
        if item["status"] in ("open", "restricted") and item["claim_id"] not in writable:
            item.update(status="blocked", reason="未通过受管证据复核，请查看审计限制与警告。")
    s.update(evidence_version=2, writable=writable, evidence=evidence, sufficient=bool(primary) and primary <= checked,
             findings=table["claims"], warnings=warnings, limitations=limitations, summary=data["summary"])
    return s["sufficient"]


def verify_evidence(root, s):
    from workflow_runs import formal_sources
    file_hash = verification_hash()
    for name in ("ledger", "contract", "audit"):
        verify(root, s["artifacts"][name], file_hash)
    for pointer in s["evidence"]:
        verify(root, pointer, file_hash)
    sources = formal_sources(root, s, file_hash)
    require(all(sources.get(cid) for cid in s["writable"]), "formal sources missing")
    require(not s["writable"] or (s.get("evidence_version") == 2 and all("effect" in item for item in s["writable"].values())),
            "re-audit legacy claims against formal results")


def check_writing(root, s):
    check_action(s, "write")
    verify_evidence(root, s)


def changed_locations(root, s, claims):
    """Keep references to affected passages. The text stays in the manuscript ledger."""
    import ledger_map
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
