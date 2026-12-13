#!/usr/bin/env python3
"""Host-driven ResearchBox workflow. JSON events in, one allowed next action out."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_state import (STATE, artifact, atomic, digest, find_project, gates, load, local, locked, log,
                            read, require, safe_input, save, verify)
from workflow_policy import (changed_locations, check_action, check_writing, contract, covered, evaluate, finish_draft,
                             integrity_tool, limits, protocol, remaining, scope_check, validate_trial,
                             verify_evidence, verify_idea)
from workflow_evidence import evidence_scope
import workflow_comparison as comparison
import workflow_layout as layout
import workflow_runs as runs
import workflow_tasks as tasks
import workflow_iteration as iteration
import workflow_matrix as matrix
import workflow_paper as paper
import workflow_workspace as workspaces

REPORT = layout.REPORT
NEXT = {"survey": "research-idea: position and pool", "choose": "choose direction",
        "investigate": "research-idea: investigate selected candidate and check report",
        "plan": "paper contract, experiment-plan and read-only inventory",
        "resources": "review resources", "implement": "implement approved scope, then freeze trial",
        "trial": "freeze smoke and pilot", "pilot": "freeze pilot", "full": "preview formal batch",
        "approve": "review exact batch", "dispatch": "dispatch approved batch",
        "running": "resume to reconcile existing work", "verify": "review smoke and pilot evidence",
        "audit": "result-audit, result-to-claim, analysis", "conclude": "review outcomes",
        "supplement": "prepare minimal supplement", "improve": "diagnose and record affected scope",
        "compile": "compile audited manuscript", "review": "independent AI review",
        "write": "paper-pipeline: draft and integrity-audit", "done": "deliver artifacts"}


def finish(s, reason, delivery=None):
    if s.get("grant"):
        b = s["batches"][-1]
        require(b["status"] == "approved", "reconcile unfinished work before delivery")
        runs.cancel_pending(s, b)
        b["status"] = "withdrawn"
        s["grant"] = None
    if delivery is None:
        delivery = ("analysis" if "audit" in s["artifacts"] else "plan" if s.get("plan") else "report")
    s.update(stage="done", status="finished", pending_decision=None, reason=reason, delivery_type=delivery)
    log(s, "delivery", "system", "report" if "draft" not in s["artifacts"] else "draft", reason)


def initialize(root, s, data):
    require(isinstance(data["goal"], str) and data["goal"].strip(), "research goal required")
    target = data.get("target", "auto")
    require(target in ("auto", "survey", "ideas", "plan", "implementation", "pilot", "analysis", "draft", "review_ready"),
            "unknown target")
    s.update(mode=data.get("mode", "default"), controls_version=1, goal=data["goal"], human_gates=gates(data), target=target, paper=data.get("paper", "paper"),
             budget=dict(limits=limits(data.get("limits", {})), consumed=limits({}), reserved=limits({})),
             scope=scope_check(data.get("scope", {})), pilot_only=False)
    require(s["paper"] in ("paper", "thesis"), "unknown paper type")
    if data.get("baseline_first") is True:
        require(target not in ("survey", "ideas", "plan", "implementation") and not data.get("import_contract"),
                "baseline_first requires a new experimental study")
        s["discovery"] = {}
    if "base_commit" in data:
        s["base_commit"] = workspaces.commit(root, data["base_commit"])
    log(s, "start", "human", target, s["goal"])
    if data.get("import_contract"):
        s["artifacts"]["contract"] = artifact(root, data["import_contract"])
        contract(root, s)
        s["stage"] = "plan"
        if data.get("manifests") or data.get("audit_only"):
            s["imports"] = [artifact(root, p) for p in data.get("manifests", [])]
            runs.formal_sources(root, s)
            s["stage"] = "audit"
    elif data.get("manifests"):
        raise ValueError("import the corresponding contract first")


def offer(root, s, gate, preview, automatic):
    s["stage"] = {"G1": "choose", "G2": "resources", "G3": "approve", "G4": "conclude"}[gate]
    token = digest([s["project_id"], s["revision"], s["round"], gate, preview])
    s["pending_decision"] = {"id": token, "gate": gate, "preview": preview}
    if gate not in s["human_gates"]:
        decide(root, s, dict(automatic, id=token), automatic=True)


def choose(root, s, choice, data, preview):
    import idea_run
    ordered = data.get("backups", [])
    require(choice in preview["candidates"] and isinstance(ordered, list)
            and len({choice, *ordered}) == len(ordered) + 1
            and set(ordered) <= set(preview["candidates"]), "invalid direction or backup list")
    folder = local(root, s["idea_dir"])
    state = read(local(folder, "idea-state.json"))
    require(pool_identity(state) == preview["pool"], "candidate pool changed")
    if data.get("accept_trial") is True:
        require(preview.get("trial_seconds") == 900, "trial not offered")
    for item in state["pool"]:
        if item["id"] != choice and not item.get("novelty"):
            idea_run.apply(folder, "decide", dict(candidate_id=item["id"], action="park",
                           reason=f"prioritize {choice}", restart="explicit backup or new G1 selection"))
    s.update(selected_idea=choice, backup_ideas=ordered, stage="investigate")
    s.pop("fallback_policy", None)
    if s.get("mandate"):
        require(len(ordered) <= s["mandate"]["backups"], "too many backups")
        if ordered and remaining(s)["wall_seconds"] > 0:
            data = dict(data, fallback_budget={k: remaining(s)[k] for k in ("wall_seconds", "gpu_seconds")})
    if "fallback_budget" in data:
        cap = limits(data["fallback_budget"])
        require(not data["fallback_budget"].keys() - {"wall_seconds", "gpu_seconds"} and ordered
                and cap["wall_seconds"] > 0, "approve a candidate order and positive fallback trial budget")
        s["fallback_policy"] = dict(order=ordered.copy(), pool=preview["pool"], limits=cap,
                                    decision=s["decisions"][-1]["id"])
        s["decisions"][-1]["fallback_policy"] = s["fallback_policy"]
    if data.get("accept_trial") is True:
        s["budget"]["limits"]["wall_seconds"] = 900
        s["pilot_only"] = True
        s["scope"]["implement"] = True


def pool_identity(state):
    return digest([(i["id"], {k: i["idea"][k] for k in ("question", "mechanism", "hypothesis")})
                   for i in state["pool"]])


def artifact_inputs(root, s, data, **fields):
    """Choose paths for omitted artifact fields while preserving registered references."""
    inputs = data.copy()
    defaults = None
    for field, role in fields.items():
        if field in inputs:
            continue
        registered = s.get(role) if role in ("idea_dir", "plan") else s["artifacts"].get(role, {}).get("path")
        if role == "baseline":
            registered = (comparison.active(s) or {}).get("baseline", {}).get("path")
        if registered is None:
            if defaults is None:
                defaults = layout.defaults_for(root)
            registered = defaults[role]
            layout.project_path(root, registered, "directory" if role == "idea_dir" else "file")
        inputs[field] = registered
    return inputs


def resources(root, s, choice, data, preview, automatic):
    require(choice in ("ready", "implement", "trial", "revise"), "unknown resource choice")
    verify(root, s["artifacts"]["inventory"])
    require(digest(runs.projected(root, s)) == preview["plan"], "experiment plan changed since G2 preview")
    if choice == "revise":
        s["stage"] = "plan"
        return
    if not automatic and "limits" in data:
        s["budget"]["limits"] = limits(data["limits"])
    if not automatic and "scope" in data:
        s["scope"] = scope_check(data["scope"])
    s["resource_confirmation"] = "verified_scope_only" if automatic else "author_inventory"
    if not preview["ready"] or choice == "ready":
        if s.get("fallback_policy") and s["selected_idea"] in s["fallback_policy"]["order"]:
            s["stage"] = "plan"
            pause_idea(s, "候补所需资源或实施范围尚未确认。")
            return
        finish(s, "已保留方案。补齐必要资源或明确实施范围后，从资源盘点继续。")
        return
    if "implement" in s["scope"].get("forbid", []) or (automatic and s["scope"].get("implement") is not True):
        finish(s, "尚无实施授权。明确允许修改的代码和配置后，从资源盘点继续。")
        return
    if choice == "trial" and remaining(s)["wall_seconds"] <= 0:
        if s.get("fallback_policy") and s["selected_idea"] in s["fallback_policy"]["order"]:
            s["stage"] = "plan"
            pause_idea(s, "候补试跑的课题预算不足。")
            return
        finish(s, "已保留实验方案。明确可用设备和试跑时间上限后，从资源盘点继续。")
        return
    s.update(implementation=True, trial_allowed=choice == "trial", stage="implement")
    check_action(s, "implement")


def approve(root, s, spec, decision, data):
    if "limits" in data:
        s["budget"]["limits"] = limits(data["limits"])
    if spec["kind"] in runs.FORMAL and s.get("pilot_only"):
        require("limits" in data and data.get("authorize_full") is True, "explicit formal budget required")
        s["pilot_only"] = False
    runs.grant(root, s, spec, decision)


def formal(root, s, spec):
    if "G3" not in s["human_gates"] and (not covered(s, spec["cost"]) or s.get("pilot_only")):
        finish(s, "正式实验的权限或余额不足。缩小批次或更新额度后重新核对。")
        return
    offer(root, s, "G3", spec, dict(choice="approve", reason="冒烟与先导已通过，已核对正式输入与预算。"))


def conclude(root, s, choice, data, preview, decision, automatic):
    if choice == "write":
        require(not s.get("matrix") or matrix.coverage(s)["complete"], "required experiments missing")
        if not s["writable"]:
            finish(s, "本轮缺少可写的正式结果。先复核缺失的证据和研究贡献。")
            return
        s["stage"] = "write"
        check_writing(root, s)
    elif choice == "supplement":
        spec = preview.get("batch")
        if not spec:
            require(not automatic, "no concrete supplement")
            require("approve_batch" not in data, "no matching preview")
            s["stage"] = "supplement"
        elif not automatic and "approve_batch" in data:
            require(data["approve_batch"] == digest(spec), "supplement differs from the reviewed scope")
            decision["approved_batch"] = digest(spec)
            s["gaps"].append(preview["gap"])
            approve(root, s, spec, decision, data)
        else:
            s["gaps"].append(preview["gap"])
            formal(root, s, spec)
    elif choice == "improve":
        require(not automatic, "method change needs explicit delegation")
        s["stage"] = "improve"
    else:
        require(choice == "report", "unknown G4 action")
        finish(s, data["reason"])


def decide(root, s, data, automatic=False):
    pending = s["pending_decision"]
    require(pending and data["id"] == pending["id"], "decision is missing, outdated or belongs to a different project")
    gate, preview = pending["gate"], pending["preview"]
    require(not automatic or gate not in s["human_gates"], "wrong decision source")
    choice = data["choice"]
    require(isinstance(choice, str) and choice, "explicit choice required")
    source = "delegated" if automatic else "human"
    binding = digest(preview)
    evidence = {"G1": s.get("idea_dir", ""), "G2": s.get("plan", ""), "G3": s.get("plan", ""),
                "G4": s["artifacts"].get("audit", {}).get("path", "")}[gate]
    decision = log(s, gate, source, choice, data["reason"], binding, evidence)
    decision.update(request=pending["id"], answer=answer_key(data))
    s["pending_decision"] = None
    if choice in ("stop", "decline"):
        finish(s, data["reason"])
    elif gate == "G1":
        if choice == "explore":
            s["stage"] = "survey"
        else:
            choose(root, s, choice, data, preview)
    elif gate == "G2":
        resources(root, s, choice, data, preview, automatic)
    elif gate == "G3":
        if choice in ("revise", "pilot", "shrink"):
            s["stage"] = {"revise": "improve", "pilot": "trial", "shrink": preview["kind"]}[choice]
            if choice == "pilot":
                s["checks"].pop("pilot", None)
        else:
            require(choice == "approve", "explicit batch approval required")
            approve(root, s, preview, decision, data)
    else:
        conclude(root, s, choice, data, preview, decision, automatic)


def register_pool(root, s, data):
    import idea_run
    folder = local(root, data["idea_dir"])
    state = read(local(folder, "idea-state.json"))
    result = idea_run.apply(folder, "status", {})
    require(result["next"] != "position", "complete research positioning first")
    ids = [i["id"] for i in state["pool"] if result["candidates"].get(i["id"], {}).get("action") != "retire"]
    if "discovery" in s:
        iteration.rank_candidates(root, s, data, state, ids)
    s["idea_dir"] = data["idea_dir"]
    if s.get("mandate"):
        iteration.pool(root, s)
        require(not any(item.get("latest") for item in state["pool"]), "unexpected reviews in fresh pool")
        s["pool_digest"] = pool_identity(state)
    if not ids or s["target"] == "ideas":
        finish(s, "没有合格方向。新增材料或改变约束后可重新探索。" if not ids else "已按要求交付候选对比。",
               "ideas" if ids else "report")
        return
    order = data["order"]
    require(len(order) == len(ids) and set(order) == set(ids), "rank every available direction")
    preview = dict(candidates=order, pool=pool_identity(state), recommendation=data["reason"])
    if s["human_gates"] == ["G1", "G3"] and not s["budget"]["limits"]["wall_seconds"]:
        preview["trial_seconds"] = 900
    offer(root, s, "G1", preview, dict(choice=order[0], reason=data["reason"], backups=order[1:1 + s.get("mandate", {}).get("backups", len(order))]))


def register_plan(root, s, data):
    require(s.get("idea_dir") or "contract" in s["artifacts"], "select an idea or import a verified contract")
    if s.get("idea_dir"):
        verify_idea(root, s)
    if "discovery" in s:
        chosen = s["discovery"]["baseline"]
        verify(root, s["artifacts"]["survey"])
        require(all(data["protocol"].get(k) == chosen[k] for k in ("baseline", "metric")),
                "plan must test the selected baseline and metric")
    if "depends_on" in data:
        dependency = data["depends_on"]
        key = workspaces.idea_key(s, dependency["idea_id"])
        entry = s.get("workspaces", {}).get(key)
        require(entry and entry["ready"] and key != workspaces.idea_key(s), "unknown dependency workspace")
        commit = workspaces.commit(root, dependency["commit"])
        require(workspaces.git(root, "merge-base", "--is-ancestor", commit, entry["branch"], optional=True)
                is not None, "dependency commit does not belong to its registered branch")
        s["idea_base"] = commit
    else:
        s.pop("idea_base", None)
    s["artifacts"]["contract"] = artifact(root, data["contract"])
    inventory = artifact(root, data["inventory"])
    s["artifacts"]["inventory"] = inventory
    entries = read(verify(root, inventory))
    require(isinstance(entries, list) and entries, "list the resources first")
    ready = True
    for item in entries:
        require(item["state"] in ("verified", "unverified", "unavailable", "unknown")
                and item["name"] and item["use"] and type(item["required"]) is bool
                and type(item["allowed"]) is bool, "invalid inventory item")
        if item["required"] and (not item["allowed"] or item["state"] != "verified"):
            ready = False
    if s.get("mandate"):
        fixed = {k: data["protocol"].get(k) for k in ("metric", "unit", "direction", "scale", "min_delta",
                                                       "stop_delta", "statistics", "formal", "baseline")}
        require(s.setdefault("registered_test", fixed) == fixed, "cannot change the registered test")
    s.update(plan=data["plan"], protocol=protocol(data["protocol"]))
    if s["checks"].get("protocol") and s["checks"]["protocol"] != digest([s["protocol"], s["artifacts"]["contract"]]):
        s.update(checks={}, round=s["round"] + 1, gaps=[])
    plan = runs.projected(root, s)
    matrix.register(root, s, plan, data)
    if s["selected_idea"]:
        ids = [c["id"] for c in plan["claims"]]
        log(s, "contract", "host", s["selected_idea"], " → " + ", ".join(ids),
            s["artifacts"]["contract"]["sha256"], data["contract"])
    if s["target"] == "plan":
        finish(s, "已按要求交付实验方案。", "plan")
        return
    preview = dict(ready=ready, inventory=inventory, plan=digest(plan), protocol=digest(s["protocol"]),
                   limits=s["budget"]["limits"], scope=s["scope"])
    offer(root, s, "G2", preview, dict(choice="implement" if s["target"] == "implementation" else "trial",
          reason="只使用已核实且获准的资源。"))


def batch_event(root, s, data):
    kind = data["kind"]
    if kind in runs.TRIAL:
        required = ("pilot",) if kind == "pilot" else ("implement", "trial")
        require(s["stage"] in required and s["target"] != "implementation", "not ready for this trial")
    else:
        require(s["stage"] == kind and kind in runs.FORMAL, "formal checks not satisfied")
    spec = runs.prepare(root, s, data)
    if kind in runs.TRIAL:
        if not runs.fallback_covered(s, spec):
            pause_idea(s, "候补共享额度不足，已保留候补顺序。")
            return
        if not covered(s, spec["cost"]):
            if spec.get("fallback_policy"):
                pause_idea(s, "课题剩余预算不足以派发候补试跑。")
                return
            finish(s, "试跑上限超出余额。可缩短试跑或更新资源盘点。")
            return
        grant = log(s, "trial", "scope", spec["id"], "符合已授权的试跑范围。", digest(spec))
        runs.grant(root, s, spec, grant)
    else:
        formal(root, s, spec)


def review_trial(root, s, data):
    b = s["batches"][-1]
    s["checks"].pop("pilot", None)
    s["checks"].pop("pilot_evaluator", None)
    if b["status"] != "success":
        if workspaces.required(s) or s.get("fallback_policy"):
            pause_idea(s, "试跑异常。先核对退出码、运行日志和数据。")
            return
        finish(s, "试跑失败。先核对退出码、运行日志和数据，定位原因后再考虑重试。", "failed")
        return
    verify(root, b["data"])
    runs.check_batch_source(root, s, b)
    comparison.check(root, s, b)
    outcome = validate_trial(root, s, b, data)
    comparison.record_development(root, s, b, outcome)
    comparison.record_result(root, s, b, outcome)
    log(s, "trial", "host", outcome, data["reason"], b["fingerprint"])
    s["checks"]["smoke"] = b["snapshot"]["sha256"]
    s["checks"]["protocol"] = digest([s["protocol"], s["artifacts"]["contract"]])
    if outcome == "smoke":
        s["stage"] = "pilot"
    elif outcome == "support":
        s["checks"]["pilot"] = b["snapshot"]["sha256"]
        if b.get("comparison"):
            s["checks"]["pilot_evaluator"] = b["comparison"]
        s["stage"] = "full"
        if s["target"] == "pilot":
            finish(s, "已按要求完成先导验证，未启动正式实验。", "pilot")
    elif (outcome == "inconclusive" and not workspaces.required(s)
          and data.get("probe") and not s.get("extra_probe")):
        s.update(stage="pilot", extra_probe=data["probe"])
    elif outcome == "reject" and iteration.select(sys.modules[__name__], root, s, data["reason"],
                                                   data.get("improvement")):
        return
    elif outcome == "reject" and s.get("fallback_policy") and not s.get("mandate"):
        advance_fallback(root, s, data["reason"])
    elif workspaces.required(s):
        pause_idea(s, "先导未达到继续条件。" if outcome == "reject" else "先导证据不足。")
    else:
        finish(s, "先导未达到继续条件，停止当前方案。" if outcome == "reject" else "先导证据不足，需要有区分力的新检查。",
               "negative" if outcome == "reject" else "inconclusive")


def pause_idea(s, reason):
    s.update(status="paused", reason=reason)
    log(s, "idea", "system", "pause", reason)


def switch_idea(root, s, idea_id, reason, source="human"):
    require(s["status"] not in ("stopped", "recovery_required") and not s.get("grant")
            and not s["pending_decision"] and all(b["status"] not in ("approved", "running") for b in s["batches"]),
            "resolve decisions and reconcile active batches before switching ideas")
    require(isinstance(idea_id, str) and idea_id, "select a different idea")
    require(isinstance(reason, str) and reason.strip(), "give a reason for switching ideas")
    import idea_run
    registered = s.get("workspaces", {})
    entry = registered.get(idea_id) or registered.get(workspaces.idea_key(s, idea_id))
    target_dir = entry["idea_dir"] if entry else s.get("idea_dir")
    idea_id = entry["idea_id"] if entry else idea_id
    require(target_dir and (target_dir, idea_id) != (s.get("idea_dir"), s.get("selected_idea")),
            "select a different idea")
    folder = local(root, target_dir)
    candidates = idea_run.apply(folder, "status", {})["candidates"]
    require(idea_id in candidates and candidates[idea_id].get("action") != "retire", "unknown or retired idea")
    if entry and entry["ready"]:
        workspaces.verify_path(root, entry)
    previous = s["selected_idea"]
    previous_dir = s.get("idea_dir")
    if previous:
        old_folder = local(root, previous_dir)
        old = candidates if target_dir == previous_dir else idea_run.apply(old_folder, "status", {})["candidates"]
        if previous in old and old[previous].get("action") not in ("park", "retire"):
            idea_run.apply(old_folder, "decide", dict(candidate_id=previous, action="park", reason=reason,
                                                     restart="explicit reselection and plan review"))
        s.setdefault("idea_history", []).append(dict(idea_id=previous, idea_dir=previous_dir, round=s["round"],
                                                    reason=reason, artifacts=s["artifacts"].copy(), plan=s.get("plan")))
    if "draft" in s["artifacts"]:
        detach_delivery(s)
    for k in ("plan", "protocol", "idea_base", "extra_probe", "evidence_version", "summary", "findings",
              "warnings", "evidence", "limitations", "recommendation", "impact", "impact_locations",
              "evidence_error", "resource_confirmation"):
        s.pop(k, None)
    s.update(selected_idea=idea_id, idea_dir=target_dir, status="active", stage="investigate", reason="",
             round=s["round"] + 1,
             checks={}, artifacts={k: v for k, v in s["artifacts"].items() if k == "survey"}, gaps=[],
             writable={}, sufficient=False, imports=[], implementation=False, trial_allowed=False)
    s.pop("matrix", None)
    if target_dir == previous_dir:
        s["backup_ideas"] = [candidate for candidate in s["backup_ideas"] if candidate != idea_id]
    else:
        s["backup_ideas"] = []
        s.pop("fallback_policy", None)
    log(s, "idea", source, idea_id, reason, evidence=previous or "")


def advance_fallback(root, s, reason):
    policy = s["fallback_policy"]
    pool = read(local(local(root, s["idea_dir"]), "idea-state.json"))
    if pool_identity(pool) != policy["pool"]:
        pause_idea(s, "候选池已变更，需要重新批准候补顺序。")
        return
    visited = {entry["idea_id"] for entry in s.get("idea_history", []) if entry["idea_dir"] == s["idea_dir"]}
    visited.add(s["selected_idea"])
    next_idea = next((idea for idea in policy["order"] if idea not in visited), None)
    if (not next_idea or runs.fallback_remaining(s, policy["decision"])["wall_seconds"] <= 0
            or remaining(s)["wall_seconds"] <= 0):
        if s.get("mandate"):
            finish(s, "无可用候补或余额，保留反证和已完成研究。", "inconclusive")
            return
        pause_idea(s, "已无获准候补或试跑余额，保留现有结果。")
        return
    try:
        switch_idea(root, s, next_idea, reason, source="approved_fallback")
    except (ValueError, OSError) as exc:
        pause_idea(s, f"候补 {next_idea} 暂不可切换。{exc}")


def analyze(root, s, data):
    enough = evaluate(root, s, data)
    if s.get("matrix"):
        coverage = matrix.coverage(s)
        if not coverage["complete"]:
            s["sufficient"] = enough = False
            if coverage["next_index"] is not None:
                batch = matrix.next_batch(root, s)
                if batch["kind"] == "full":
                    try:
                        spec = runs.prepare(root, s, batch)
                    except (ValueError, KeyError) as exc:
                        s["warnings"].append(f"matrix blocked: {exc}")
                    else:
                        formal(root, s, spec)
                        return
            if not s.get("mandate") or s["target"] == "analysis":
                finish(s, "必做实验尚未完成。核对失败项和依赖。", "incomplete")
                return
    if s["target"] == "analysis":
        finish(s, "已按要求交付分析报告。", "analysis")
        return
    preview = dict(summary=s["summary"], writable=s["writable"], findings=s["findings"],
                   audit=s["artifacts"]["audit"], remaining=remaining(s))
    choice, reason = "report", "现有授权和预算内没有能改变核心判断的补充实验，保留分析报告。"
    if enough and "write" in s["scope"].get("forbid", []):
        reason = "分析已完成，写稿超出本次委托范围。"
    elif enough and s["paper"] == "paper" and not integrity_tool().is_file():
        reason = "分析已完成。安装 paper 包及 integrity-audit 后可从已核验论断继续写作。"
    elif enough:
        choice, reason = "write", "论文所需的主论断均有通过审计的证据。"
    proposal = data.get("supplement")
    if proposal and (not enough or "G4" in s["human_gates"]):
        gap = proposal["gap"]
        require(gap["claim_id"] in contract(root, s) and gap["missing"] and gap["changes_if"],
                "specify a testable gap")
        primary = contract(root, s)[gap["claim_id"]]["primary"].lower() == "true"
        if ((primary or "G4" in s["human_gates"]) and proposal.get("same_method") is True
                and proposal.get("new_information") is True and proposal["kind"] == "supplement"):
            try:
                spec = runs.prepare(root, s, proposal)
                require(all(j["claim_id"] == gap["claim_id"] for j in spec["jobs"]), "batch unrelated to gap")
            except (ValueError, OSError, KeyError) as exc:
                s["warnings"].append(f"supplement unavailable: {exc}")
            else:
                if covered(s, spec["cost"]) and not s.get("pilot_only"):
                    preview.update(batch=spec, gap=digest(sorted(runs.evaluations(spec))),
                                   gap_detail=gap, approve_batch=digest(spec))
                    if not enough:
                        choice, reason = "supplement", gap["changes_if"]
    if not enough and choice == "report" and iteration.select(sys.modules[__name__], root, s,
                                                               s["summary"], data.get("improvement")):
        return
    s["recommendation"] = dict(choice=choice, reason=reason)
    offer(root, s, "G4", preview, dict(choice=choice, reason=reason))


def detach_delivery(s):
    s["previous_draft"] = s["artifacts"].pop("draft")
    s.pop("quality", None)
    for name in ("ms_ledger", "links", "visual_links", "quality", "pdf"):
        s["artifacts"].pop(name, None)


def review_delivery(root, s, *, readonly=False):
    """Reopen only the delivery, never overwrite an edited manuscript or renew execution grants."""
    if s["status"] == "stopped":
        s.update(writable={}, sufficient=False)
        return
    paused = s["status"] == "paused"
    if s["status"] == "recovery_required":
        try:
            verify(root, s["artifacts"]["contract"])
        except (ValueError, OSError):
            return
        s["reason"] = "合同已恢复，须重新审计。"
        if not readonly:
            s["status"] = "active"
    if "ledger" in s["artifacts"] and s["stage"] in ("write", "compile", "review", "conclude", "done"):
        try:
            verify_evidence(root, s)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            change(root, s, dict(kind="result", reason=f"evidence changed: {exc}"), source="system")
            s["reason"] = f"证据变动，需重新审计。{exc}"
            code = "changed_input"
            if "legacy" in str(exc):
                code = "legacy"
            elif "incompatible" in str(exc) or "install matching" in str(exc):
                code = "incompatible"
            s["evidence_error"] = dict(code=code, detail=str(exc))
            try:
                verify(root, s["artifacts"]["contract"])
            except (ValueError, OSError):
                s.update(status="recovery_required", reason="合同已变动。恢复原合同后 resume，或显式变更协议重做计划。")
            if paused:
                s["status"] = "paused"
            elif readonly:
                s["status"] = "recovery_required"
            return
    if "draft" not in s["artifacts"] or s["stage"] not in ("done", "compile", "review"):
        return
    if s["stage"] == "done" and s["status"] != "finished":
        return
    try:
        if s.get("quality"):
            paper.check(root, s)
        for name in ("draft", "ms_ledger", "links", "visual_links"):
            if name in s["artifacts"]:
                verify(root, s["artifacts"][name])
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        detach_delivery(s)
        s.update(stage="write", status="active", reason=f"交付文件已变动，请重新核验稿件与映射。{exc}")
        if readonly:
            s["status"] = "recovery_required"
        else:
            log(s, "delivery", "system", "recheck", s["reason"])


def change(root, s, data, source="human"):
    kind = data["kind"]
    require(s["stage"] != "running", "reconcile active tasks before modifying scope")
    if kind == "presentation":
        log(s, "change", "human", kind, data["reason"])
        return
    if kind == "mode":
        require(not s["pending_decision"] and not s.get("grant"), "resolve or withdraw the open decision first")
        s["human_gates"] = gates(data, s["human_gates"])
        s["mode"] = data.get("mode", "custom")
        log(s, "change", "human", kind, data["reason"])
        return
    require(s["status"] != "stopped", "stopped project cannot grant new jobs")
    if kind == "budget":
        updated = limits(data["limits"])
        require(all(updated[k] >= v for k, v in s["budget"]["consumed"].items()), "already consumed")
        s["budget"]["limits"] = updated
        log(s, "change", "human", kind, data["reason"])
        if not s.get("grant") or covered(s, s["batches"][-1]["cost"]):
            return
        kind = "batch" if s["batches"][-1]["kind"] in runs.FORMAL else "resources"
    recheck_g4 = False
    if s.get("grant"):
        b = s["batches"][-1]
        if b["kind"] == "supplement" and "G3" not in s["human_gates"]:
            recheck_g4 = any(item.get("approved_batch") == b["fingerprint"] for item in s["decisions"])
            if recheck_g4 and s["gaps"]:
                s["gaps"].pop()
        b["status"] = "withdrawn"
        runs.cancel_pending(s, b)
    s.update(pending_decision=None, grant=None)
    if s["status"] != "paused":
        s.update(status="active", reason="")
    if "limits" in data:
        s["budget"]["limits"] = limits(data["limits"])
    if "scope" in data:
        require(kind in ("resources", "direction"), "changed scope requires resource review")
        s["scope"] = scope_check(data["scope"])
    stages = {"direction": "survey", "hypothesis": "investigate", "resources": "plan",
              "code": "trial", "protocol": "plan", "batch": "full", "result": "audit"}
    require(kind in stages, "unknown change type")
    stage = stages[kind]
    if kind == "result":
        require(source == "system" or s.get("imports") or any(b["kind"] in runs.FORMAL for b in s["batches"]),
                "no results to re-audit")
        # Invalidation must not depend on reading a file that triggered the invalidation.
        known = [item["claim_id"] for item in s.get("findings", [])] or list(s.get("writable", {}))
        if not known and source != "system":
            known = list(contract(root, s))
        claims = data.get("claims", known)
        require(isinstance(claims, list) and (claims or source == "system") and set(claims) <= set(known),
                "unknown claim")
        if s["artifacts"].get("draft"):
            try:
                verify(root, s["artifacts"]["draft"])
                s["impact_locations"] = changed_locations(root, s, claims)
            except (OSError, ValueError, KeyError):
                s["impact_locations"] = ["原稿或映射已变动，请逐处复核稿件和图表。"]
            detach_delivery(s)
        for k in ("summary", "findings", "recommendation", "warnings", "evidence", "limitations"):
            s.pop(k, None)
        for k in ("audit", "ledger"):
            s["artifacts"].pop(k, None)
        s.update(writable={}, sufficient=False, impact=claims)
    elif kind == "batch":
        require("pilot" in s["checks"], "pilot required")
        if recheck_g4:
            stage = "audit"
        elif data.get("supplement"):
            stage = "supplement"
    else:
        if kind == "resources" and s.get("idea_dir") and data.get("resources"):
            import idea_run
            updated = idea_run.apply(local(root, s["idea_dir"]), "update", {"resources": data["resources"]})
            if not updated.get("claim_eligible"):
                stage = "investigate"
        if kind != "resources" or data.get("invalidate_trial") is True:
            s["round"] += 1
            if "draft" in s["artifacts"]:
                detach_delivery(s)
            for k in ("summary", "findings", "warnings", "evidence", "impact", "evidence_error",
                      "impact_locations", "recommendation", "limitations"):
                s.pop(k, None)
            for k in ("ledger", "audit", "draft", "ms_ledger", "links", "visual_links"):
                s["artifacts"].pop(k, None)
            s.update(checks={}, gaps=[], writable={}, sufficient=False, imports=[])
            s.pop("extra_probe", None)
        if kind == "direction":
            s.update(selected_idea=None, backup_ideas=[])
        if kind != "code":
            s.update(implementation=False, trial_allowed=False)
    affected = {"survey": ("G1", "G2", "G3", "G4"), "investigate": ("G2", "G3", "G4"),
                "plan": ("G2", "G3", "G4"), "trial": ("G3", "G4"), "full": ("G3", "G4"),
                "supplement": ("G3", "G4"), "audit": ("G4",)}
    for item in s["decisions"]:
        if item["gate"] in affected[stage] and "expired" not in item:
            item["expired"] = data["reason"]
    log(s, "change", source, kind, data["reason"])
    s["stage"] = stage


def repair(root, s, data):
    require(s["status"] not in ("stopped", "paused") and s.get("implementation") and
            s["scope"].get("repair") is True and "repair" not in s["scope"].get("forbid", []),
            "repair outside scope")
    require(s["batches"] and s["batches"][-1]["status"] == "failed"
            and s["stage"] in ("verify", "audit", "done", "improve"), "diagnose a failed run first")
    require(data.get("cause") == "implementation", "environment, permission and resource issues require re-planning")
    kind = data["action"]
    require(kind in ("patch", "rebuild") and data["issue"].strip(), "identify the failure and choose a remedy")
    # Patches change the source hash and the batch ID. Keep the allowance on the failed scientific task.
    batch = s["batches"][-1]
    failed = sorted({j["claim_id"] for j in batch["jobs"] if j["status"] == "failed"})
    key = digest([s["selected_idea"], s["artifacts"]["contract"]["sha256"], batch["kind"], failed])
    history = s.setdefault("attempts", {})
    if key not in history:
        # Earlier releases indexed attempts by free text. Preserve charges for matching failed tasks.
        legacy = {d["binding"] for d in s["decisions"] if d["gate"] == "repair" and "issue" not in d
                  and any(b["round"] == d["round"] - 1 and b["kind"] == batch["kind"]
                          and any(j["claim_id"] in failed and j["status"] == "failed" for j in b["jobs"])
                          for b in s["batches"])}
        history[key] = {k: sum(history[h][k] for h in legacy if h in history) for k in ("patch", "rebuild")}
    attempts = history[key]
    require(attempts[kind] < 2, "repair limit reached")
    require(kind != "rebuild" or (attempts["patch"] >= 2 and data.get("generated_only") is True),
            "rebuild only generated code after targeted repairs")
    attempts[kind] += 1
    change(root, s, dict(kind="code", reason=data["reason"]), source="scope")
    if s.get("mandate"):
        s["stage"] = "implement"
    log(s, "repair", "scope", kind, data["reason"], key)["issue"] = data["issue"]


def record(root, s, data):
    event = data["event"]
    stage = s["stage"]
    if event == "switch_idea":
        switch_idea(root, s, data["idea_id"], data["reason"])
        return
    if event == "change":
        if "limits" in data:
            updated = limits(data["limits"])
            require(all(v <= s["budget"]["limits"][k] for k, v in updated.items()),
                    "increasing limits requires operator authorization")
            require(all(updated[k] >= v for k, v in s["budget"]["consumed"].items()), "already consumed")
        if s.get("mandate"):
            require("scope" not in data and data["kind"] not in ("direction", "mode"),
                    "use the operator channel for scope changes")
        change(root, s, data)
        return
    if event == "repair":
        repair(root, s, data)
        return
    require(s["status"] == "active" and not s["pending_decision"], "paused, finished or awaiting a decision")
    discovery = iteration.discovery_step(s)
    if discovery and event not in ("blocked", "comparison"):
        require(event == discovery, "expected discovery event: " + discovery)
        if event != "pool":
            iteration.record_discovery(root, s, data)
            return
    if event == "comparison":
        comparison.register(root, s, artifact_inputs(root, s, data, baseline="baseline"))
    elif event == "blocked":
        require(stage != "running", "reconcile runs first")
        finish(s, data["reason"], "blocked")
    elif event == "survey" and stage == "survey" and s["target"] == "survey":
        data = artifact_inputs(root, s, data, report="survey")
        s["artifacts"]["survey"] = artifact(root, data["report"])
        finish(s, "已按要求交付调查报告。", "survey")
    elif event == "pool" and stage == "survey" and s["target"] != "survey":
        register_pool(root, s, artifact_inputs(root, s, data, idea_dir="idea_dir"))
    elif event == "fallback" and stage == "investigate":
        import idea_run
        folder = local(root, s["idea_dir"])
        current = idea_run.apply(folder, "status", {})["candidates"].get(s["selected_idea"], {})
        if current.get("action") not in ("retire", "park"):
            idea_run.apply(folder, "decide", dict(candidate_id=s["selected_idea"], action="park",
                           reason=data["reason"], restart="new evidence or explicit reselection"))
        if s["backup_ideas"]:
            choice = s["backup_ideas"].pop(0)
            log(s, "G1", "backup", choice, data["reason"])
            s["selected_idea"] = choice
        elif "G1" in s["human_gates"]:
            s["stage"] = "survey"
        else:
            finish(s, data["reason"])
    elif event == "investigation" and stage == "investigate" and s.get("mandate"):
        import idea_run
        folder, state, item = iteration.current(root, s)
        require(pool_identity(state) == s["pool_digest"], "changed pool")
        require(data["decision"]["action"] in ("keep", "retire"), "finish novelty check")
        idea_run.apply(folder, "decide", dict(data["decision"], candidate_id=item["id"]))
    elif event == "eligible" and stage == "investigate":
        if s.get("mandate"):
            iteration.verified(root, s)
        data = artifact_inputs(root, s, data, report="idea_report")
        s["artifacts"]["idea_report"] = artifact(root, data["report"])
        verify_idea(root, s)
        s["stage"] = "plan"
    elif event == "plan" and stage == "plan":
        register_plan(root, s, artifact_inputs(root, s, data, contract="contract", plan="plan", inventory="inventory"))
    elif event == "implementation" and stage == "implement":
        check_action(s, "implement")
        workspaces.source(root, s)
        if not s["trial_allowed"] or s["target"] == "implementation":
            finish(s, "实验代码已交付，尚未启动试跑。", "implementation")
        else:
            s["stage"] = "trial"
    elif event == "batch":
        batch_event(root, s, data)
    elif event == "trial" and stage == "verify":
        review_trial(root, s, data)
    elif event == "analysis" and stage == "audit":
        analyze(root, s, artifact_inputs(root, s, data, audit="audit", ledger="ledger"))
    elif event == "draft" and stage == "write":
        fields = {"draft": "draft"}
        if s["paper"] != "thesis":
            fields.update(ms_ledger="ms_ledger", links="links")
        data = artifact_inputs(root, s, data, **fields)
        finish_draft(root, s, data)
        if s["target"] == "review_ready":
            paper.prepare(root, s, data)
            return
        finish(s, "已交付本地稿件和证据链接，未向外部发布。", "draft")
    else:
        raise ValueError(f"event {event} not allowed at {stage}")


def status(s):
    pending = s["pending_decision"]
    next_action = iteration.discovery_step(s) or NEXT[s["stage"]]
    if s["stage"] == "write" and s["paper"] == "thesis":
        next_action = "thesis-pipeline: chapter evidence and revision guidance"
    if pending:
        next_action = "wait for " + pending["gate"]
    if s["status"] == "recovery_required":
        next_action = "restore changed inputs or revise protocol, then resume" if s["stage"] == "audit" else "resume to recheck delivery"
    if s["status"] in ("paused", "stopped"):
        next_action = s["status"]
    out = {k: s[k] for k in ("project_id", "revision", "goal", "target", "mode", "controls_version", "upgrade_backup", "takeover", "round", "human_gates", "stage",
           "status", "scope", "pending_decision", "selected_idea", "backup_ideas", "artifacts", "checks",
           "reason", "revisions", "revision_reason", "unresolved", "summary", "warnings", "writable", "impact", "impact_locations", "previous_draft",
           "recommendation", "limitations", "idea_dir", "plan", "attempts") if k in s}
    if "discovery" in s:
        out["discovery"] = s["discovery"]
        out["development"] = s.get("development")
    finished = s["status"] == "finished"
    delivery = s.get("delivery_type", "draft" if "draft" in s["artifacts"] else "report") if finished else None
    goal = "draft" if s["target"] == "auto" else s["target"]
    met = delivery == goal and (delivery != "draft" or "draft" in s["artifacts"])
    if delivery == "review_ready":
        met = met and bool(s.get("quality", {}).get("report")) and "pdf" in s["artifacts"]
    out.update(delivery_type=delivery, target_met=met, termination_reason=s.get("reason") if finished or
               s["status"] in ("stopped", "paused", "recovery_required") else None,
               remaining_work=[] if met else [goal], recovery_action=None if met else s.get("reason") or next_action,
               quality_status="passed" if delivery == "review_ready" and met else
               "draft_only" if delivery == "draft" else "unverified")
    if s.get("quality"):
        out["review_progress"] = dict(version=s["quality"]["version"], completed=len(s["quality"]["reviews"]),
                                      required=len(paper.ROLES))
    if s.get("matrix"):
        out["coverage"] = matrix.coverage(s)
    if "mandate" in s:
        out.update(driver=s["driver"], mandate=s["mandate"], iterations=s.get("iterations", []))
    out["evidence_scope"] = evidence_scope(s)
    if not out["evidence_scope"]["valid"]:
        out["writable"] = {}
    out.update(next=next_action, budget=dict(s["budget"], remaining=remaining(s)), recent=s["decisions"][-3:])
    if s.get("comparison"):
        out["comparison"] = dict(comparison.active(s), version=s["comparison"])
        out["comparison_rankings"] = comparison.rankings(s)
    if workspaces.required(s) or s.get("workspaces"):
        entries = s.get("workspaces", {})
        out["workspace"] = entries.get(workspaces.idea_key(s))
        out["workspaces"] = [dict(entry, active=key == workspaces.idea_key(s)) for key, entry in entries.items()]
        if s["stage"] == "implement" and s["status"] == "active" and not (
            out["workspace"] and out["workspace"]["ready"]
        ):
            out["next"] = "create idea workspace before modifying code or configuration"
        out["idea_runs"] = [
            dict(b["idea"], batch=b["id"], round=b["round"], status=b["status"],
                 manifests=[j["manifest"] for j in b["jobs"] if "manifest" in j])
            for b in s["batches"] if b.get("idea")
        ]
    if s.get("fallback_policy"):
        policy = s["fallback_policy"]
        out["fallback"] = dict(policy, remaining=runs.fallback_remaining(s, policy["decision"]))
    if s["batches"] and s["batches"][-1]["round"] == s["round"]:
        b = s["batches"][-1]
        out["batch"] = dict(id=b["id"], status=b["status"], kind=b["kind"], cost=b["cost"],
                            jobs=[{k: j[k] for k in ("id", "card_id", "seed", "status", "metrics", "manifest",
                                                    "runtime", "reason") if k in j} for j in b["jobs"]])
        if b.get("comparison"):
            out["batch"]["comparison"] = b["comparison"]
        if any(j.get("runtime") in ("unknown", "orphaned", "interrupted") for j in b["jobs"]):
            out["next"] = "launch uncertain; preserve reservations and reconcile, never resubmit"
    return out


def budget_text(amount):
    parts = [f"{amount['wall_seconds']:,.2f} 秒"]
    if amount["gpu_seconds"]:
        parts.append(f"{amount['gpu_seconds'] / 3600:.4g} GPU 小时")
    if amount["api_cost"]:
        parts.append(f"API 费用 {amount['api_cost']:.6g}")
    return "，".join(parts)


def report(root, s):
    out = status(s)
    labels = {"idea_report": "选题依据", "contract": "论文合同", "inventory": "可用资源", "ledger": "论断账本",
              "audit": "结果审计", "ms_ledger": "稿件审计", "links": "论断映射", "draft": "本地交付稿",
              "visual_links": "图表来源", "survey": "调查报告"}
    actions = {"write": "写作", "supplement": "补实验", "report": "交分析报告", "improve": "修订方案"}
    summary = s.get("summary") or s.get("reason") or out["next"]

    def project_link(path):
        return "../../" + quote(path, safe="/")

    lines = ["# 科研进展与交接", "", s["goal"], "",
             f"目标 {s['target']} · 交付 {out['delivery_type'] or '待完成'} · 达成 {'是' if out['target_met'] else '否'}", "",
             f"第 {s['round']} 轮 · {s['selected_idea'] or '未指定方向'} · [决定记录](../../PIPELINE.md)",
             "", "## 本轮结论", "", summary, "", "## 成果与证据", ""]
    for k, ref in s["artifacts"].items():
        lines.append(f"- [{labels.get(k, k)}]({project_link(ref['path'])})")
    if s.get("discovery", {}).get("baseline"):
        chosen = s["discovery"]["baseline"]
        lines.extend([f"- 基线 {chosen['baseline']} · {chosen['metric']} · {chosen['source']}",
                      f"- 待验证失败模式 {chosen['failure']}", f"- 复现方案 {chosen['reproduction']}"])
        for cid in s["discovery"].get("order", []):
            row = s["discovery"]["assessment"][cid]
            lines.append(f"- {cid} · {row['gap']} · 反例 {row['counterexample']} · "
                         f"验证 {row['probe']} · 预算 {row['cost']} · 停止条件 {row['stop']}")
    if s.get("plan"):
        lines.append(f"- [实验计划]({project_link(s['plan'])})")
    scope = out["evidence_scope"]
    for row in scope["claims"]:
        cid = row["claim_id"]
        if row["status"] in ("open", "restricted"):
            label = "仅限" if row["status"] == "restricted" else "支持"
            unit = row["metric"].get("display_unit", row["metric"]["unit"])
            path, separator, key = row["pointer"].partition("#")
            target = project_link(path) + separator + quote(key, safe="")
            lines.append(f"- {cid} {label} {row['wording']} · [{row['value']}]({target})"
                         f" · {unit} · {row['coverage']['n_seeds']} 个种子"
                         + (f" · {row['supports']}" if row["supports"] else ""))
        else:
            lines.append(f"- {cid} 暂不可写。{row['reason']}")
        for record in row["coverage"]["experiments"]:
            lines.append(f"  - {record['card']} {record['reason']}")
    if s.get("limitations"):
        lines += ["", "## 反证、局限与缺口", "", *s["limitations"]]
    if s.get("impact_locations"):
        lines += ["", "## 更正影响", "", *s["impact_locations"]]
    lines += ["", "## 实验覆盖与预算", ""]
    kinds = {"trial": "冒烟与先导", "smoke": "冒烟", "pilot": "先导", "full": "正式", "supplement": "补充"}
    for b in s["batches"]:
        if b["round"] != s["round"]:
            continue
        failures = [j["id"] + " " + j.get("reason", j["status"]) for j in b["jobs"] if j["status"] != "success"]
        started = sum("started" in j for j in b["jobs"])
        lines.append(f"- [{b['id']}](../../runs/_batches/{b['id']}/) · {kinds[b['kind']]} · 计划 {len(b['jobs'])}，"
                     f"启动 {started}，成功 {len(b['jobs']) - len(failures)}")
        lines.extend(f"  - [{j['id']}]({project_link(j['manifest']['path'])})"
                     for j in b["jobs"] if j["status"] == "success" and "manifest" in j)
        lines.extend(f"  - {failure}" for failure in failures)
    lines += ["", "| 额度 | 已消耗 | 已预留 | 剩余 |", "| --- | --- | --- | --- |",
              "| " + " | ".join(budget_text(v) for v in (s["budget"]["limits"], s["budget"]["consumed"],
                                                         s["budget"]["reserved"], remaining(s))) + " |",
              "", "## 后续与恢复条件", "", s.get("reason") or out["next"], *s.get("warnings", [])]
    if s.get("recommendation") and s["stage"] == "conclude" and s["pending_decision"]:
        rec = s["recommendation"]
        lines.append(f"- 建议{actions[rec['choice']]}。{rec['reason']}")
        preview = s["pending_decision"]["preview"]
        if preview.get("batch"):
            batch = preview["batch"]
            lines.append(f"- {preview['gap_detail']['missing']}。{preview['gap_detail']['changes_if']}。"
                         f"{batch['id']} 共 {len(batch['jobs'])} 项，成本上限 {budget_text(batch['cost'])}。")
    atomic(local(root, layout.EVIDENCE_SCOPE),
           json.dumps(scope, ensure_ascii=False, allow_nan=False, indent=2) + "\n")
    if s.get("mandate"):
        driver = s["driver"]
        lines.extend(["", "## 监督程序", "", f"Codex 已调用 {driver['calls']} 次，上限 {s['mandate']['model_calls']} 次。",
                      driver.get("error", ""), f"尚缺必做项 {out.get('coverage', {}).get('remaining', '未登记')}。"])
    atomic(local(root, REPORT), "\n".join(lines) + "\n")
    if s.get("mandate"):
        import workflow_archive
        workflow_archive.export(root, s, out)


def control(root, s, cmd, data):
    require(s["status"] != "stopped", "stopped project cannot restart")
    require(s["status"] != "finished" or cmd != "pause", "finished project cannot pause")
    if cmd == "resume":
        if s["status"] == "paused":
            s["status"] = "active"
            if s.get("driver"):
                s["driver"].update(failures=0, retry_after=0)
        runs.reconcile(root, s)
        if s.get("takeover"):
            require(s["stage"] != "running", "finish active jobs before resuming edits")
            kind = s.pop("takeover")["kind"]
            if kind != "draft":
                change(root, s, dict(kind=kind, reason="resume after single task"))
            elif s["stage"] == "done":
                s["status"] = "finished"
        review_delivery(root, s)
        if s.get("grant"):
            b = runs.active(root, s, s["batches"][-1]["id"])
            if b["gpu"]:
                local(root, f"runs/_batches/{b['id']}/PAUSE").unlink(missing_ok=True)
        return
    s["status"] = "paused" if cmd == "pause" else "stopped"
    if cmd == "stop":
        s.update(pending_decision=None, writable={}, sufficient=False)
    if s.get("grant"):
        b = s["batches"][-1]
        folder = local(root, "runs/_batches/" + b["id"])
        if cmd == "pause" and b["gpu"]:
            (folder / "PAUSE").touch()
        if cmd == "stop":
            (folder / "STOP").touch()
            runs.cancel_pending(s, b)
            if data.get("cancel") is True:
                (folder / "CANCEL").touch()
                for j in b["jobs"]:
                    marker = local(root, f"runs/_runtime/{j['id']}/CANCEL")
                    if j["status"] == "started" and marker.parent.exists():
                        marker.touch()
            if b["status"] == "approved":
                b["status"] = "withdrawn"
                s["grant"] = None
            runs.reconcile(root, s)
    log(s, "control", "human", cmd, data.get("reason", cmd))


def answer_key(data):
    return digest({k: v for k, v in data.items() if k != "revision"})


def inspect_project(root, problem=None):
    names = ["PIPELINE.md", "idea-state.json", "ideas/idea-state.json", "docs/ideas/idea-state.json",
             "PAPER_CONTRACT.md", "experiment_cards.json", "claim-ledger.csv", "paper.md", "paper.tex", "runs"]
    try:
        defaults = layout.defaults_for(root)
        names.extend(defaults[key] for key in ("contract", "plan", "ledger", "draft"))
        names.append(defaults["idea_dir"] + "/idea-state.json")
    except (OSError, ValueError):
        pass
    return dict(status="recovery_required" if problem else "unmanaged",
                next="verify provenance before import" if not problem else
                     "inspect artifacts and reconcile existing work; do not dispatch or overwrite state",
                reason=problem, found=[p for p in dict.fromkeys(names) if (root / p).exists()])


def apply(root, cmd, data=None, batch=None):
    root = Path(root).resolve()
    if cmd == "layout-init":
        return layout.scaffold(root)
    if cmd == "layout-check":
        return layout.inspect(root)
    data = {} if data is None else data
    require(isinstance(data, dict), "expected JSON object")
    safe_input(data)
    require(find_project(root) in (None, root), "use the managed project root")
    if cmd in ("backup", "restore"):
        import workflow_archive
        if cmd == "backup":
            return workflow_archive.backup(root, data)
        return status(workflow_archive.restore(root, data))
    if cmd in ("doctor", "start", "supervise"):
        import workflow_supervisor as supervisor
        if cmd == "doctor":
            return supervisor.doctor(root, load(root) if (root / STATE).exists() else None)
        if cmd == "start":
            state = supervisor.start(sys.modules[__name__], root, data)
            if data.get("prepare_only"):
                return state
        return supervisor.supervise(sys.modules[__name__], root, data.get("once", False))
    if cmd == "task" and data.get("kind") == "read":
        return tasks.snapshot(root, data, load(root)["revision"])
    if cmd == "dispatch":
        runs.dispatch(root, batch, data.get("revision"))
        return status(load(root))
    if cmd in ("status", "report", "check"):
        if not (root / STATE).exists():
            require(cmd == "status", "no managed state")
            return inspect_project(root, "missing state" if (root / ".researchbox").exists() else None)
        try:
            s = load(root)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            if cmd == "status":
                return inspect_project(root, str(exc))
            raise
        # Read-only views must not advertise an obsolete delivery. Resume persists this transition.
        if cmd in ("status", "report") or data.get("action") != "write":
            review_delivery(root, s, readonly=True)
        if cmd == "check":
            check_action(s, data["action"])
            if data["action"] in ("dispatch", *runs.TRIAL, *runs.FORMAL):
                runs.active(root, s, s["batches"][-1]["id"])
            if data["action"] in ("implement", "worktree", "setup", "repair"):
                verify(root, s["artifacts"]["inventory"])
                runs.projected(root, s)
                if s.get("idea_dir"):
                    verify_idea(root, s)
                if data["action"] in ("implement", "repair"):
                    workspaces.source(root, s)
            if data["action"] == "write":
                check_writing(root, s)
        elif cmd == "report":
            report(root, s)
        return status(s)
    with locked(root, None if cmd == "decide" else data.get("revision"), create=cmd == "init") as s:
        if cmd == "init":
            initialize(root, s, data)
        elif cmd == "reconcile":
            runs.reconcile(root, s)
        elif cmd == "authorize":
            require(s["status"] == "paused" and not s.get("grant") and not s["pending_decision"],
                    "pause and reconcile before changing authority")
            new = limits(data.get("limits", s["budget"]["limits"]))
            require(not s.get("mandate") or not new["api_cost"], "unsupported metered service")
            require(all(new[k] >= v for k, v in s["budget"]["consumed"].items()), "already consumed")
            if "scope" in data:
                change(root, s, dict(kind="resources", scope=data["scope"], reason=data["reason"], invalidate_trial=True))
            s["budget"]["limits"] = new
            log(s, "authorize", "human", "limits", data["reason"])
        elif cmd in ("mode", "task", "upgrade"):
            tasks.operator(root, s, cmd, data, control)
        elif cmd == "record":
            record(root, s, data)
        elif cmd == "workspace":
            check_action(s, "worktree")
            require(workspaces.idea_key(s), "select an idea before creating its workspace")
            require(not s.get("grant") and not any(b["status"] in ("approved", "running") for b in s["batches"]),
                    "reconcile active batches before preparing an idea workspace")
            require(not any(b["round"] == s["round"] and not b.get("idea") for b in s["batches"]),
                    "re-plan with change kind=resources and invalidate_trial=true before isolating a legacy round")
            verify(root, s["artifacts"]["inventory"])
            runs.projected(root, s)
            verify_idea(root, s)
            entry = workspaces.register(root, s)
            if not entry["ready"]:
                # Persist ownership before Git creates a branch or worktree.
                save(root, s)
            workspaces.allocate(root, entry)
        elif cmd == "decide":
            if not any(d.get("answer") == answer_key(data) for d in s["decisions"]):
                require(s["status"] == "active", "project inactive")
                require(data.get("revision", s["revision"]) == s["revision"], "stale workflow revision")
                decide(root, s, data)
        elif cmd in ("pause", "resume", "stop"):
            control(root, s, cmd, data)
        else:
            raise ValueError("unknown operation")
    if (s["status"] in ("finished", "stopped", "recovery_required") or s["stage"] in ("conclude", "write")
            or (cmd == "resume" and s["stage"] == "audit" and s.get("impact"))):
        report(root, s)
    return status(s)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cmd", choices=["backup", "restore", "start", "supervise", "doctor", "init", "status", "check", "record", "decide", "dispatch",
                                        "pause", "stop", "resume", "report", "workspace", "mode", "task", "upgrade", "authorize", "reconcile", "layout-init",
                                        "layout-check", "_run"])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--batch")
    parser.add_argument("--run-id")
    parser.add_argument("--revision", type=int)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--cancel", action="store_true")
    args = parser.parse_args()
    try:
        if args.cmd == "_run":
            return 0 if runs.worker(args.project.resolve(), args.batch, args.run_id) else 1
        data = json.load(sys.stdin) if args.cmd in ("backup", "restore", "start", "init", "record", "decide", "check", "mode", "task", "authorize") else {}
        if args.once:
            require(args.cmd in ("start", "supervise"), "--once applies to start/supervise")
            data["once"] = True
        if args.revision is not None:
            data["revision"] = args.revision
        if args.cancel:
            require(args.cmd == "stop", "cancel applies only to stop")
            data["cancel"] = True
        result = apply(args.project, args.cmd, data, args.batch)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        if args.cmd in ("layout-init", "layout-check", "doctor") and not result["ok"]:
            return 2
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RuntimeError, ImportError,
            csv.Error, OverflowError) as exc:
        print(json.dumps({"error": str(exc), "next": "inspect status and artifacts; do not replay unknown runs"},
                         ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
