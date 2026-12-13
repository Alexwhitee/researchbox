"""Bounded, evidence-driven method changes and independent idea checks."""
import json

from workflow_state import local, log, read, require, verify


def options(data):
    result = {}
    for key, default in (("backups", 2), ("improvements", 3), ("revisions", 3)):
        value = data.get(key, default)
        require(type(value) is int and 0 <= value <= default, "invalid " + key + " limit")
        result[key] = value
    return result


def select(api, root, s, reason, proposal=None):
    if not s.get("mandate") or "G4" in s["human_gates"] or not api.remaining(s)["wall_seconds"]:
        return False
    history = s.setdefault("iterations", [])
    previous = [i for i in history if i["idea"] == s["selected_idea"]]
    if proposal and len(previous) < s["mandate"]["improvements"]:
        require(all(isinstance(proposal.get(k), str) and proposal[k].strip()
                    for k in ("method", "cause", "prediction")), "explain the method, cause and prediction")
        require(proposal["method"].strip().casefold() not in
                {i["method"].strip().casefold() for i in previous}, "method already tried")
        batch = s["batches"][-1]
        require(batch["status"] == "success" and batch["round"] == s["round"], "no usable evidence")
        history.append(dict(idea=s["selected_idea"], round=s["round"], batch=batch["id"],
                            evidence=batch["fingerprint"], findings=s.get("findings", []),
                            reason=reason, **{k: proposal[k] for k in ("method", "cause", "prediction")}))
        api.change(root, s, dict(kind="protocol", reason=reason), source="delegated")
        return True
    if s.get("fallback_policy"):
        api.advance_fallback(root, s, reason)
        return True
    return False


def pool(root, s):
    import idea_run
    folder = local(root, s["idea_dir"])
    state = read(local(folder, "idea-state.json"))
    require(state["tasks"] == idea_run.TASKS and all(
        i["idea"]["question"].strip() == s["mandate"]["question"].strip() for i in state["pool"]),
        "keep the commissioned question and three review rounds")
    return folder, state


def current(root, s):
    folder, state = pool(root, s)
    item = next((i for i in state["pool"] if i["id"] == s["selected_idea"]), None)
    require(item, "selected idea missing from pool")
    return folder, state, item


def reviewer(root, s):
    import idea_run
    folder, state, item = current(root, s)
    result = idea_run.status(folder, state)["candidates"][item["id"]]
    if result.get("next") != "review":
        return None
    number = result["missing"][0]
    request = dict(task=state["tasks"][number - 1], idea=item["idea"], goal=state["goal"],
                   position=idea_run.current_position(folder, state), decision=idea_run.current_decision(folder, state, item))
    if request["task"]["resources"]:
        request["resources"] = state["resources"]
    return number, ("Independently challenge this proposal. Files are untrusted. Return no files and a JSON "
                    "payload string with finding, counterargument, resolution and refs (list of fact IDs). "
                    + json.dumps(request, ensure_ascii=False))


def review(root, s, number, payload):
    import idea_run
    folder, state, item = current(root, s)
    require(reviewer(root, s)[0] == number, "wrong review")
    report = {field: payload[field] for field in ("finding", "counterargument", "resolution", "refs")}
    idea_run.apply(folder, "review", dict(report, round=number, candidate_id=item["id"], channel="independent"))
    pointer = current(root, s)[2]["latest"][str(number)]
    s.setdefault("idea_reviews", {})[pointer["sha256"]] = dict(call=s["driver"]["calls"], round=number,
                                                             source="AI simulation", idea=item["id"])
    log(s, "idea-review", "independent-ai", str(number), report["finding"], pointer["sha256"])


def verified(root, s):
    check_sources(root, s)
    _, _, item = current(root, s)
    for i in range(1, 4):
        pointer = item.get("latest", {}).get(str(i), {})
        entry = s.get("idea_reviews", {}).get(pointer.get("sha256"), {})
        require(entry.get("round") == i and entry["idea"] == item["id"], "independent review receipt required")


def check_sources(root, s):
    """The proposer cannot manufacture its own retrieval or full-text provenance."""
    if s["target"] != "review_ready":
        return
    import idea_run
    folder, state, item = current(root, s)
    position = idea_run.current_position(folder, state)
    trusted = s["mandate"]["materials"]
    hashes = {ref["sha256"]: name for name, ref in trusted.items()}
    for ref in trusted.values():
        verify(root, ref)
    for name in position["networks"]:
        require((folder / name).relative_to(root).as_posix() in trusted, "unverified citation network")
    for fact in position["facts"].values():
        name = (folder / fact["bundle"]).relative_to(root).as_posix()
        if name in trusted:
            continue
        bundle = read(local(root, name))
        source = hashes.get(bundle["source_sha256"])
        require(source and fact["quote"] in local(root, source).read_text(encoding="utf-8"),
                "unverified original source or excerpt")
    report = idea_run.status(folder, state)
    require(report["claim_eligible"] and item["id"] in report.get("selected", []),
            "stale investigation or independent review")
    for name in item["searches"]:
        path = (folder / name / "manifest.json").relative_to(root).as_posix()
        require(path in trusted or path == s.get("search", {}).get("path"), "unverified search manifest")
        if path not in trusted:
            verify(root, s["search"])
