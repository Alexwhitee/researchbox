"""Managed evidence decisions shared by delivery, reports and revalidation."""
from __future__ import annotations

import csv
import math

from workflow_claims import check_quantities
from workflow_state import local, read, require, verification_hash, verify

VERSION = 3


def gate_tool():
    try:
        import ledger_map
    except ImportError as exc:
        raise ValueError("missing ledger_map: install matching workflow contracts") from exc
    require(getattr(ledger_map, "GATE_VERSION", None) == 3,
            "incompatible ledger_map: update the workflow contracts")
    try:
        import claim_ledger
    except ImportError as exc:
        raise ValueError("missing claim_ledger: install matching result-to-claim") from exc
    require(getattr(claim_ledger, "MANAGED_LEDGER_VERSION", None) == 1,
            "incompatible claim_ledger: update result-to-claim")
    return ledger_map


def metric(obj, key):
    for name in key.split("."):
        obj = obj[name]
    require(type(obj) in (int, float) and math.isfinite(obj), f"missing finite scalar {key}")
    return obj


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def comparison_inputs(root, obj, registered, key):
    from workflow_runs import paired_tool
    require(obj.get("spec"), "rerun comparison with its original specification")
    path = local(root, obj["spec"])
    require(paired_tool().compare(path, root) == obj and obj.get("eligible_for_formal") is True,
            "comparison differs from fresh recomputation")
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
    if fraction:
        require(0 <= measured <= 1 and 0 <= baseline <= 1, "fraction outside [0, 1]")
    delta = (measured - baseline) * (1 if direction == "higher" else -1)
    require(math.isfinite(delta), "non-finite formal effect")
    return dict(candidate=measured, baseline=baseline, direction=direction, delta=delta, fraction=fraction, passed=delta > 0)


def coverage(root, state, cid, registered, used, key):
    groups = {}
    for path, meta in registered.items():
        groups.setdefault(meta["card"], set()).add(path)
    failures = {}
    for batch in state["batches"]:
        if batch["round"] == state["round"] and batch["kind"] in ("full", "supplement"):
            for job in batch["jobs"]:
                if job["claim_id"] == cid and job["status"] != "success":
                    failures.setdefault(job["card_id"], []).append(
                        dict(seed=job["seed"], status=job["status"], reason=job.get("reason", "")))
    records, conflicts, included = [], [], []
    for card in sorted(groups.keys() | failures.keys()):
        paths = groups.get(card, set())
        selected = paths & used
        if selected:
            included.append(card)
        failed = failures.get(card, [])
        notes = []
        incomplete = False
        missing = set()
        prior = None
        if failed:
            notes.append("存在未成功的任务")
        if paths:
            spec = registered[min(paths)]["seed_protocol"]
            completed = {registered[p]["seed"] for p in paths}
            missing = set(spec.get("seeds", [])) - completed
            incomplete = bool(missing or len(completed) < spec.get("n_seeds", 0) or (selected and selected != paths))
            if incomplete:
                notes.append("种子覆盖不完整")
            datasets = {((registered[p]["data"] or {}).get("sha256"), registered[p]["split"]) for p in paths}
            if len(datasets) > 1:
                notes.append("同卡数据范围不同，禁止合并")
            elif not selected or selected != paths:
                if any(registered[p]["paired"] for p in paths):
                    notes.append("配对报告未纳入本次比较")
                else:
                    rule = registered[min(paths)]["criterion"] or {}
                    prior = formal_effect(root, registered, paths, key or rule.get("metric"), None)
                    if prior is None:
                        notes.append("缺少同口径判据")
                    elif not prior["passed"]:
                        value = prior.get("delta", prior.get("value"))
                        notes.append(f"未通过正式判据（{value:g}）")
        if notes:
            conflicts.append(card)
        records.append(dict(card=card, included=bool(selected), failures=failed, excluded_effect=prior,
                            incomplete=incomplete, missing_seeds=sorted(missing),
                            reason="，".join(notes) or ("已纳入" if selected else "另行核验，未合并"),
                            results=[dict(path=p, seed=registered[p]["seed"], included=p in used,
                                          manifest=registered[p]["manifest"], sha256=registered[p]["sha256"],
                                          data=registered[p]["data"], split=registered[p]["split"],
                                          imported=registered[p].get("imported", False)) for p in sorted(paths)]))
    return dict(included_cards=included, conflicting_cards=conflicts, experiments=records,
                n_seeds=len({registered[p]["seed"] for p in used}))


def resolve(root, claim, proof, registered, bind):
    import claim_ledger
    name, key, _ = claim_ledger.split_pointer(claim["evidence_pointer"])
    bind(name)
    obj = read(local(root, name))
    pair = None
    if obj.get("format") == "researchbox-comparison-v1":
        used, pair = comparison_inputs(root, obj, registered, key)
        for path, expected in obj["sources"].items():
            require(bind(path)["sha256"] == expected, "changed comparison source")
    else:
        used = {name}
        if name not in registered:
            used = set(proof.get("mean_of", []))
            require(used and used <= set(registered), "unregistered or preliminary evidence")
            group = {(registered[p]["card"], registered[p]["split"], (registered[p]["data"] or {}).get("sha256"))
                     for p in used}
            require(len(group) == 1 and len(used) == len({registered[p]["seed"] for p in used}),
                    "mean requires distinct seeds on one card and dataset")
            values = [metric(read(local(root, path)), key) for path in used]
            require(math.isclose(metric(obj, key), math.fsum(values) / len(values)), "wrong seed mean")
        require(all(key in registered[p]["metrics"] for p in used), "metric outside the frozen card")
        require(not any(registered[p]["paired"] for p in used), "paired job requires a comparison report")
    datasets = {(registered[p]["data"] or {}).get("sha256") for p in used}
    require(int(claim["n_datasets"] or 0) == len(datasets), "dataset count differs from verified coverage")
    seeds = {registered[p]["seed"] for p in used}
    require(0 < int(claim["n_seeds"] or 0) == len(seeds), "seed count differs from verified coverage")
    return name, used, key, formal_effect(root, registered, used, key, pair), pair is not None


def assess(root, state, row, claim, proof, registered, warnings, bind):
    cid = row["claim_id"]
    notes, reasons, sources = [], [], []
    wording = ""
    for field, label in (("does_not_support", "不支持的范围"), ("missing_evidence", "缺口")):
        if claim.get(field):
            notes.append(f"{label}为 {claim[field]}")
    used, key, effect = set(), None, None
    eligible = row["status"] in ("open", "restricted")
    if eligible:
        path, used, key, effect, row["paired"] = resolve(root, claim, proof, registered, bind)
        if state.get("protocol", {}).get("statistics"):
            import workflow_statistics
            effect = workflow_statistics.interval(root, used, effect, state["protocol"]["statistics"], key)
        sources.append(dict(bind(path), key=key))
        for source in sorted(used - {path}):
            rule = registered[source]["criterion"] or {}
            sources.append(dict(bind(source), key=rule.get("metric", key)))
    else:
        reasons.append(dict(code="static", detail=row["reason"]))

    covered = coverage(root, state, cid, registered, used, key)
    for record in covered["experiments"]:
        if record["card"] in covered["conflicting_cards"]:
            notes.append(f"{record['card']} {record['reason']}")
    independence = dict(method="unknown", basis="", limitations="")
    measure = {}
    if eligible:
        for check in ("recomputed", "fair", "independent", "uncertainty", "alternatives"):
            if proof.get(check) is not True:
                reasons.append(dict(code=check, detail=f"缺少审查依据 {check}"))
        if all(registered[p].get("checked_units") for p in used):
            independence.update(method="unit_id", basis="已核对评测和选择样本标识，无交集")
        else:
            for field in ("basis", "limitations"):
                value = proof.get("independence_" + field)
                if isinstance(value, str) and not gate_tool().is_placeholder(value):
                    independence[field] = value.strip()
            if independence["basis"] and independence["limitations"]:
                independence["method"] = "manual"
                notes.append(f"独立性由人工核查，依据为 {independence['basis']}。局限为 {independence['limitations']}")
            else:
                reasons.append(dict(code="independence_unverified", detail="缺少样本标识，须填写人工独立性依据和局限"))
        if effect is None:
            reasons.append(dict(code="criterion", detail="无法复核预定指标、基线或正式判据"))
        else:
            rule = registered[min(used)]["criterion"]
            protocol = state.get("protocol", {})
            unit = rule.get("unit", registered[min(used)].get("unit", protocol.get("unit", "unknown")))
            if effect.get("fraction"):
                unit = "fraction"
            measure = dict(effect, name=rule["metric"], unit=unit)
            if key == "delta_percentage_points":
                measure["display_unit"] = "percentage points"
            elif key == "candidate_over_baseline":
                measure["display_unit"] = "ratio"
            elif claim["value"].endswith("%"):
                measure["display_unit"] = "%"
            if effect.get("test") == "estimate":
                notes.append(f"仅报告观测值 {key} = {effect['value']:g}（{path}）")
                reasons.append(dict(code="observation", detail="观测值不能证明比较性论断"))
            elif not effect["passed"]:
                for record in covered["experiments"]:
                    if record["included"]:
                        record["reason"] += "，未通过正式判据"
                        notes.append(f"{record['card']} 未通过正式判据")
                reasons.append(dict(code="failed_criterion", detail="未通过正式判据，保留负结果"))
                covered["conflicting_cards"] = sorted(set(covered["conflicting_cards"] + covered["included_cards"]))
        if covered["conflicting_cards"] and effect and effect["passed"]:
            if any(r["included"] and r["incomplete"] for r in covered["experiments"]):
                require(row["status"] == "restricted" and proof.get("coverage_limit"),
                        "incomplete seed coverage needs a limited conclusion and explicit scope")
            limit = proof.get("coverage_limit")
            if claim["verdict"] == "partial" and isinstance(limit, str) and not gate_tool().is_placeholder(limit):
                notes.append(limit.strip())
            else:
                reasons.append(dict(code="coverage", detail="结果冲突或覆盖不足，须限缩结论并记录适用范围"))
        resolution = proof.get("warning_resolution")
        if any(w.startswith(cid + ":") for w in warnings) and not (isinstance(resolution, str) and resolution.strip()):
            reasons.append(dict(code="warning", detail="账本警告尚未解释"))
        if not reasons:
            wording = row["revision"] if row["status"] == "restricted" else claim["claim"]
            try:
                check_quantities(wording, measure)
            except ValueError as exc:
                reasons.append(dict(code="quantity", detail=str(exc)))
        if reasons:
            row["status"] = "blocked"
            row["reason"] = "。".join(r["detail"] for r in reasons)
            warnings.append(f"{cid}: {row['reason']}")
    if reasons:
        wording = ""
    supports = claim.get("supports", "") if row["status"] == "open" else ""
    if supports:
        try:
            check_quantities(supports, measure)
        except ValueError:
            warnings.append(f"{cid}: 账本支持说明含未核实数字，已从交接中移除。")
            supports = ""
    row.update(wording=wording, metric=measure, coverage=covered, independence=independence, sources=sources,
               reasons=reasons, limitations=notes, pointer=claim.get("evidence_pointer", ""),
               value=claim.get("value", ""), supports=supports)


def writable_claims(findings):
    return {r["claim_id"]: dict(wording=r["wording"], restricted=r["status"] == "restricted",
                                pointer=r["pointer"], effect=r["metric"])
            for r in findings if r["status"] in ("open", "restricted")}


def evaluate(root, s, data):
    from workflow_policy import contract
    from workflow_runs import formal_sources

    ledger_map = gate_tool()
    import claim_ledger
    file_hash = verification_hash()
    evidence = {}

    def reference(name):
        return dict(path=name, sha256=file_hash(local(root, name)))

    def bind(name):
        evidence[name] = reference(name)
        return evidence[name]

    contract_path = verify(root, s["artifacts"]["contract"], file_hash)
    claims = contract(root, s)
    ledger, audit = reference(data["ledger"]), reference(data["audit"])
    require(local(root, data["audit"]).stat().st_size > 0, "empty audit report")
    s["artifacts"].update(ledger=ledger, audit=audit)
    records = [ledger_map.normalize_row(row) for row in rows(local(root, data["ledger"]))]
    table = ledger_map.gate_rows(contract_path, local(root, data["ledger"]))
    require(not table["orphans"], "claim outside the current paper contract")
    for record in records:
        if record.get("evidence_pointer"):
            bind(claim_ledger.split_pointer(record["evidence_pointer"])[0])
    errors, warnings = claim_ledger.validate(records, root, precise=True, managed=True)
    require(not errors, f"invalid evidence: {errors}")
    by_id = {r["claim_id"]: r for r in records}
    require(all(set(claim_ledger.FIELDS) <= row.keys() for row in records), "incomplete claim ledger columns")
    sources = formal_sources(root, s, file_hash)
    checked, primary, limitations = set(), set(), []
    for row in table["claims"]:
        cid = row["claim_id"]
        if row["primary"]:
            primary.add(cid)
        claim = by_id.get(cid, {})
        if claim:
            require(" ".join(claim["claim"].split()) == " ".join(claims[cid]["statement"].split()),
                    f"{cid}: ledger statement differs from contract; use revision to narrow it")
        proof = data.get("checks", {}).get(cid, {})
        assess(root, s, row, claim, proof, sources.get(cid, {}), warnings, bind)
        limitations.extend(f"- {cid} {note}" for note in row["limitations"])
        if row["wording"] and proof.get("minimum_met") is True and proof.get("valuable") is True:
            checked.add(cid)
    file_hash.finish()
    s.pop("evidence_error", None)
    s.update(evidence_version=VERSION, writable=writable_claims(table["claims"]), evidence=list(evidence.values()),
             sufficient=bool(primary) and primary <= checked, findings=table["claims"], warnings=warnings,
             limitations=limitations, summary=data["summary"])
    return s["sufficient"]


def verify_evidence(root, s):
    from workflow_runs import formal_sources
    gate_tool()
    require(s.get("evidence_version") == VERSION and s.get("findings")
            and s["writable"] == writable_claims(s["findings"]), "re-audit legacy or inconsistent evidence")
    file_hash = verification_hash()
    for name in ("ledger", "contract", "audit"):
        verify(root, s["artifacts"][name], file_hash)
    for pointer in s["evidence"]:
        verify(root, pointer, file_hash)
    if any(r.get("paired") for r in s["findings"]):
        from workflow_runs import paired_tool
        paired_tool()
    sources = formal_sources(root, s, file_hash)
    require(all(sources.get(cid) for cid in s["writable"]), "formal sources missing")
    file_hash.finish()


def evidence_scope(s):
    current = (s.get("evidence_version") == VERSION and "ledger" in s["artifacts"]
               and s["stage"] in ("write", "compile", "review", "conclude", "done") and s["status"] != "stopped")
    return dict(scope="managed", evidence_version=VERSION, project_id=s["project_id"], revision=s["revision"],
                round=s["round"], valid=current, claims=s.get("findings", []) if current else [],
                reasons=[s["evidence_error"]] if s.get("evidence_error") else [])
