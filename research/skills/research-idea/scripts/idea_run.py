#!/usr/bin/env python3
"""Checkpoint one local investigation. The host supplies scientific judgments as JSON."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from idea_evidence import (check_claims, digest, fields, local, normalize, position, read,
                           require, search_pool)

CORE = ("question", "hypothesis", "mechanism")
TASKS = [{"task": "价值否决", "resources": False}, {"task": "区分能力", "resources": False},
         {"task": "重新选择", "resources": True}]
PROBE = ("最强替代解释", "三组对照", "数据与独立单位", "控制与混杂", "主指标与阈值依据",
         "预算与停止条件", "失败样本", "支持假设", "支持简单方案", "证据不足")
INVALID = (KeyError, ValueError, TypeError, AttributeError, IndexError, OSError)


def write(root, name, data):
    path = local(root, name)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with temp:
            temp.write((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def save_record(root, item, kind, record):
    sha = digest(record)
    leaf = "novelty-decision.json" if kind == "novelty" else "record.json"
    name = f"{kind}/{item['id']}/{sha[:16]}/{leaf}"
    write(root, name, record)
    pointer = {"path": name, "sha256": sha}
    item.setdefault(kind, []).append(pointer)
    return pointer


def load_record(root, pointer):
    data = read(root, pointer["path"])
    require(digest(data) == pointer["sha256"], "record changed since checkpoint")
    return data


def core(idea):
    fields(idea, *CORE)
    return {k: normalize(idea[k]) for k in CORE}


def new_idea(state, draft):
    fields(draft, "draft")
    require(draft.get("source", "generated") in ("author", "generated"), "unknown candidate source")
    idea = dict(core(draft), draft=draft["draft"], title=draft.get("title", ""),
                source=draft.get("source", "generated"))
    key = digest(core(idea))
    require(key not in state["seen"], "duplicate scientific direction")
    state["seen"].append(key)
    return idea


def current_position(root, state):
    require(state.get("position"), "missing research position")
    stored = read(root, "research-position.json")
    require(state.get("position") == digest(stored), "position changed; submit position again")
    graph, versions = position(root, stored["input"])
    require(versions == stored["evidence"] and graph == read(root, "citation-graph.json"),
            "source, map or graph changed; refresh position")
    return stored["input"]


def decision_snapshot(state, item, searches):
    return {"core": core(item["idea"]), "draft": digest(item["idea"]["draft"]),
            "position": state.get("position"), "searches": searches}


def current_decision(root, state, item):
    require(item.get("novelty"), "missing novelty check")
    record = load_record(root, item["novelty"][-1])
    require(record.get("snapshot") == decision_snapshot(state, item, search_pool(root, item["searches"])[2]),
            "novelty check is stale")
    if record["action"] == "retire" and "resource" in record:
        require(record.get("resources_seen") == state["resources"], "resource constraint changed")
    return record


def review_snapshot(state, item, task):
    return {"candidate_id": item["id"], **core(item["idea"]), "goal": state["goal"],
            "task": task, "resources": state["resources"] if task["resources"] else None,
            "position": state["position"], "decision": item["novelty"][-1]["sha256"]}


def review_key(report):
    # Round, channel and reviewer labels do not make a repeated argument new.
    return tuple(normalize(report[k]).casefold().strip(" .。!?！？") for k in ("finding", "counterargument"))


def review_status(root, state, item, proposed=None):
    seen = set()
    missing, independent = [], True
    for i, task in enumerate(state["tasks"], 1):
        pointer = item.get("latest", {}).get(str(i))
        try:
            report = load_record(root, pointer) if pointer else {}
            if report.get("snapshot") != review_snapshot(state, item, task):
                missing.append(i)
            elif review_key(report) in seen:
                missing.append(i)
            else:
                if not proposed or i != proposed["round"]:
                    seen.add(review_key(report))
                if report["channel"] == "self-review":
                    independent = False
        except INVALID:
            missing.append(i)
    require(not proposed or review_key(proposed) not in seen, "duplicate review: examine another counterargument")
    return missing, independent


def status(root, state):
    result = {"revisions_left": state["limit"] - state["spent"], "reexplored": state["reexplored"],
              "candidates": {}, "outcome": "insufficient", "claim_eligible": False}
    try:
        pos = current_position(root, state)
    except INVALID as exc:
        return dict(result, next="position", reason=str(exc))
    if pos["gaps"]:
        return dict(result, next="position", gaps=pos["gaps"])
    if not state["pool"]:
        return dict(result, next="pool")
    ready, retired, independent = [], [], True
    pending = []
    for item in state["pool"]:
        cid = item["id"]
        info = result["candidates"][cid] = {}
        if item.get("pending"):
            info["next"] = "compare"
        else:
            try:
                decision = current_decision(root, state, item)
                action = info["action"] = decision["action"]
                if action in ("keep", "retire"):
                    missing, external = review_status(root, state, item)
                    if missing:
                        info.update(next="review", missing=missing)
                    else:
                        info["independent"] = external
                        independent &= external
                        if action == "keep":
                            ready.append(cid)
                        elif external:
                            retired.append(cid)
                elif action == "investigate":
                    info["next"] = "resolve_gap" if item.get("supplemented") else "supplement"
            except INVALID as exc:
                info.update(next="decide", reason=str(exc))
        if "next" in info:
            pending.append((item["source"] != "author", cid, info["next"]))
    if pending:
        # Surface blocked investigations without starving other available directions.
        pending.sort(key=lambda p: (p[2] == "resolve_gap", p[0]))
        _, result["current"], result["next"] = pending[0]
    elif ready:
        result.update(next="report", outcome="recommended", selected=ready, claim_eligible=independent)
    elif not state["reexplored"] and not state.get("budget_boundary"):
        result.update(next="pool")
    elif len(retired) == len(state["pool"]):
        result.update(next="report", outcome="no_qualified")
    else:
        result.update(next="resolve_gap")
    return result


def decide(root, state, item, data, pos):
    fields(data, "action", "reason")
    action = data["action"]
    require(action in ("keep", "retire", "investigate", "park"), "unknown action")
    require(not item.get("pending"), "compare revisions first")
    searches = list(dict.fromkeys(item["searches"] + data.get("searches", [])))
    pool = search_pool(root, searches)
    if item.get("followup") and action in ("keep", "retire"):
        require(item.get("supplemented") and set(item["followup"]) <= pool[0].keys(),
                "targeted search not yet completed")
    if action == "park":
        fields(data, "restart")
    elif action == "investigate":
        if not item.get("supplemented"):
            require(not item.get("followup"), "targeted followup already pending")
            require(isinstance(data["followup"], list), "expected a list of followup queries")
            queries = [normalize(q).casefold() for q in data["followup"]]
            require(1 <= len(set(queries)) == len(queries) <= 3 and all(queries), "use 1-3 distinct queries")
            require(not set(queries).intersection(pool[0]), "reuse successful queries")
            item["followup"] = queries
        else:
            require(not data.get("followup"), "only one supplement allowed")
    elif action == "retire" and "resource" in data:
        fields(data, "resource")
        require(data["resource"] in state["resources"], "retirement needs an explicit constraint")
    elif action == "retire" and data.get("execution_status") == "not_required":
        fields(data, "merit_ref", "counterargument")
        require(data["merit_ref"] in pos["facts"], "ungrounded merit rejection")
    else:
        require(not pos["gaps"], "unresolved position")
        require(data.get("execution_status", "complete") == "complete", "novelty execution incomplete")
        check_claims(data, item["idea"]["draft"], pos["facts"], pool, item.get("followup", []))
    item["searches"] = searches
    record = dict(data, candidate_id=item["id"], snapshot=decision_snapshot(state, item, pool[2]))
    if action == "retire" and "resource" in data:
        record["resources_seen"] = state["resources"]
    save_record(root, item, "novelty", record)


def apply(root, command, data):
    """Commit state last. Immutable receipts left by an interruption are safe to replay."""
    root = Path(root)
    if command == "init":
        require(not local(root, "idea-state.json").exists(), "run already exists; use status")
        fields(data, "goal", "resources")
        if "budget_boundary" in data:
            fields(data, "budget_boundary")
        limit = data.get("limit", 3)
        require(type(limit) is int and limit >= 0, "invalid revision budget")
        state = dict(goal=data["goal"], resources=data["resources"], tasks=TASKS,
                     pool=[], seen=[], spent=0, limit=limit, reexplored=False,
                     budget_boundary=data.get("budget_boundary"))
    else:
        state = read(root, "idea-state.json")
    if command == "status":
        return status(root, state)
    if command == "position":
        graph, versions = position(root, data)
        record = {"input": data, "evidence": versions}
        state["position"] = digest(record)
        write(root, f"revisions/positions/{state['position']}.json", record)
        write(root, "citation-graph.json", graph)
        write(root, "research-position.json", record)
    elif command == "pool":
        require(not current_position(root, state)["gaps"], "resolve position before proposing candidates")
        entries = data["candidates"]
        if state["pool"]:
            require(status(root, state)["next"] == "pool", "re-exploration unavailable")
            fields(data, "reason")
            state["reexplored"] = data["reason"]
        require(isinstance(entries, list) and 1 <= len(entries) <= 7, "expected 1-7 candidates")
        if len(entries) < 3 and not state["reexplored"] and not state.get("budget_boundary"):
            require(all(e.get("source") == "author" for e in entries), "generate 3-7 initial candidates")
        for entry in entries:
            idea = new_idea(state, entry)
            item = {"id": f"I{len(state['pool']) + 1}", "source": idea["source"], "idea": idea, "searches": []}
            save_record(root, item, "revisions", {"original": idea})
            state["pool"].append(item)
    elif command == "update":
        if "resources" in data:
            fields(data, "resources")
            state["resources"] = data["resources"]
        if "tasks" in data:
            require(isinstance(data["tasks"], list) and data["tasks"], "empty review schedule")
            for task in data["tasks"]:
                fields(task, "task")
                require(type(task["resources"]) is bool, "task needs resources flag")
            require(any(t["resources"] for t in data["tasks"]), "review resources at least once")
            state["tasks"] = data["tasks"]
    elif command != "init":
        pos = current_position(root, state)
        cid = data["candidate_id"]
        item = next((i for i in state["pool"] if i["id"] == cid), None)
        require(item, "unknown candidate id")
        if command == "decide":
            decide(root, state, item, data, pos)
        elif command == "supplement":
            require(item.get("followup") and not item.get("supplemented"), "no supplement available")
            require(load_record(root, item["novelty"][-1])["action"] == "investigate", "no active investigation")
            manifest = read(root, str(Path(data["search"]) / "manifest.json"))
            actual = [normalize(q["query"]).casefold() for q in manifest["query_plan"]["items"]]
            require(sorted(actual) == sorted(item["followup"]), "supplement does not match planned queries")
            if manifest["status"] in ("success", "partial_success"):
                search_pool(root, [data["search"]])
                item["searches"].append(data["search"])
            item["supplemented"] = {"search": data["search"], "status": manifest["status"]}
        elif command == "review":
            require(not item.get("pending"), "compare first")
            decision = current_decision(root, state, item)
            require(decision["action"] in ("keep", "retire"), "resolve direction first")
            fields(data, "finding", "counterargument", "resolution")
            require(data["channel"] in ("independent", "peer", "self-review"), "invalid review channel")
            require(data["refs"] and set(data["refs"]) <= pos["facts"].keys(), "unknown review anchor")
            number = data["round"]
            require(type(number) is int and 1 <= number <= len(state["tasks"]), "unknown round")
            missing, _ = review_status(root, state, item, data)
            require(not missing or number <= missing[0], "complete earlier review tasks first")
            task = state["tasks"][number - 1]
            record = dict(data, snapshot=review_snapshot(state, item, task), resources_seen=state["resources"])
            item.setdefault("latest", {})[str(number)] = save_record(root, item, "reviews", record)
        elif command == "title":
            fields(data, "title")
            item["idea"]["title"] = data["title"]
        elif command == "revise":
            require(not item.get("pending") and state["spent"] < state["limit"], "pending or out of budget")
            require(current_decision(root, state, item)["action"] == "keep", "only revise retained work")
            fields(data, "reason")
            proposal = data["proposal"]
            if core(proposal) != core(item["idea"]):
                new_idea(state, proposal)
            fields(proposal, "draft")
            require(normalize(proposal["draft"]) != normalize(item["idea"]["draft"]), "unchanged draft")
            proposed_hash = digest(normalize(proposal["draft"]))
            require(proposed_hash not in item.get("attempted", []), "repeated revision")
            item.setdefault("attempted", []).append(proposed_hash)
            state["spent"] += 1
            item["pending"] = save_record(root, item, "revisions",
                                          {"before": item["idea"], "after": proposal, "reason": data["reason"]})
        elif command == "compare":
            change = load_record(root, item["pending"])
            fields(data, "before_review", "after_review", "choice", "reason")
            require(data["choice"] in ("before", "after"), "invalid choice")
            require(not pos["gaps"], "resolve position before comparing")
            require(data["choice"] == "before" or data["improvement"] in
                    ("contribution", "testability", "defect"), "no substantive improvement")
            searches = list(dict.fromkeys(item["searches"] + data["searches"]))
            evidence = search_pool(root, searches)[2]
            save_record(root, item, "revisions", dict(data, change=item.pop("pending"),
                        shared_searches=evidence, position=state["position"], resources=state["resources"]))
            item["idea"] = change[data["choice"]]
            item["searches"] = searches
        else:
            raise ValueError("unknown command")
    result = status(root, state)
    state["resume"] = {k: result[k] for k in ("current", "next", "revisions_left") if k in result}
    write(root, "idea-state.json", state)
    return result


def check_report(root, meta, candidates):
    state = read(root, "idea-state.json")
    result = status(root, state)
    if meta["outcome"] == "insufficient":
        require(meta["evidence_sufficient"] == "false", "insufficient must disclose missing evidence")
        if result["next"] != "report":
            require(meta["review"] != "complete", "cannot claim completed review before resolving gaps")
        return []
    require(result["outcome"] == meta["outcome"], f"outcome inconsistent; next: {result}")
    require((meta["claim_eligible"] == "true") == result["claim_eligible"], "claim_eligible mismatch")
    expected = "complete" if result["claim_eligible"] or meta["outcome"] == "no_qualified" else "self-review"
    require(meta["review"] == expected, "review channel mismatch")
    require(meta["exploration"] == "complete" and meta["execution_recorded"] == "true"
            and meta["artifact_ready"] == "true", "incomplete execution")
    require(meta["novelty"] != "incomplete" and meta["evidence_sufficient"] == "true", "incomplete evidence")
    errors, seen = [], []
    for title, block in candidates:
        match = re.match(r"^(I[1-9]\d*)\b", title)
        require(match, "use I1, I2, ... for investigated candidates")
        cid = match[1]
        seen.append(cid)
        item = next((i for i in state["pool"] if i["id"] == cid), None)
        require(item, f"unknown candidate {cid}")
        record = current_decision(root, state, item)
        require(record["action"] == "keep", "candidate not retained")
        require(meta["novelty"] == "complete", "novelty incomplete")
        require(re.search(r"^\*\*查新结论\*\*[：:]\s*" + re.escape(record["novelty_status"]), block, re.M),
                f"{cid}: novelty verdict differs from the decision")
        hypothesis = re.search(r"^\*\*可证伪科学假设\*\*[：:](.+)", block, re.M)
        require(hypothesis and core(item["idea"])["hypothesis"] in normalize(hypothesis[1]),
                f"{cid}: stale hypothesis")
        for claim in record["claims"]:
            require(claim["text"] in block, f"{cid}: current claim absent from report")
            for comparison in claim["matches"]:
                ref = comparison["ref"]
                anchor = meta["reference_map"][ref]
                link = f"](#{anchor})" if meta.get("citation_style") == "custom" else f"[{anchor}](#ref-{anchor})"
                require(link in block, f"{cid}: missing {ref} citation")
        for label in PROBE:
            if not re.search(rf"^\*\*{label}\*\*[：:][ \t]*\S", block, re.M):
                errors.append(f"{cid}: missing probe field {label}")
    require(sorted(seen) == sorted(result.get("selected", [])), "report and retained candidate ids differ")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("command", choices=("init", "position", "pool", "decide", "supplement", "review",
                                            "revise", "compare", "title", "update", "status"))
    parser.add_argument("input", nargs="?", type=Path, help="JSON action file (default: stdin)")
    args = parser.parse_args()
    try:
        if args.command == "status":
            data = {}
        else:
            data = json.loads(args.input.read_text(encoding="utf-8")) if args.input else json.load(sys.stdin)
        print(json.dumps(apply(args.directory, args.command, data), ensure_ascii=False, indent=2))
        return 0
    except INVALID as exc:
        print(f"idea_run: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
