"""A registered batch schedule. Derive coverage from receipts, never from the plan's status fields."""
from workflow_state import artifact, digest, read, require, verify


def register(root, s, plan, data):
    s.pop("matrix", None)
    strict = s.get("mandate") and s["target"] not in ("plan", "implementation") and s["budget"]["limits"]["wall_seconds"]
    if "matrix" not in data and not strict:
        return
    batches = data.get("matrix")
    require(isinstance(batches, list) and batches, "register the experiment matrix before implementation")
    if "discovery" in s:
        pilots = [b for b in batches if b["kind"] in ("trial", "pilot")]
        require(len(pilots) == 1, "register one development comparison per round")
        require(len({job["card_id"] for job in pilots[0]["jobs"]}) == 1,
                "use a single development card with all seeds")
        if s.get("comparison"):
            require(pilots[0].get("comparison") is True, "use the frozen development comparison")
    cards = {c["id"]: c for c in plan["cards"]}
    enrolled, rows, roles = {}, [], {}
    for index, batch in enumerate(batches):
        require(batch["kind"] in ("trial", "smoke", "pilot", "full") and batch["jobs"], "invalid matrix batch")
        role = "holdout" if batch["kind"] == "full" else "selection"
        require(batch["data"] in s["scope"]["data"] and roles.setdefault(batch["data"], role) == role,
                "unauthorized input or conflicting data roles")
        ref = artifact(root, batch["data"])
        seen = set()
        for j in batch["jobs"]:
            cid = j["card_id"]
            card = cards[cid]
            kind = card.get("requirement")
            require(kind in ("required", "conditional", "optional"), "declare requirement on every card")
            require((role == "holdout") == (card["evidence_label"] == "FORMAL_CLAIM_EVIDENCE"),
                    "mismatched data role")
            require(len(card["datasets"]) == 1 and len(card["baselines"]) <= 1,
                    "split each dataset, baseline and configuration into its own card")
            if "discovery" in s and batch["kind"] in ("trial", "pilot"):
                require(kind == "required" and card["baselines"] == [s["protocol"]["baseline"]],
                        "required pilot must use the selected baseline")
            condition = card.get("when_success")
            require((kind == "conditional" and condition in card["dependencies"]) or
                    (kind != "conditional" and not condition), "conditional card requires a success dependency")
            require(enrolled.setdefault(cid, index) == index and (cid, j.get("seed")) not in seen,
                    "duplicate matrix cell")
            seen.add((cid, j.get("seed")))
            rows.append(dict(card=cid, claim=card["claim_id"], dataset=card["datasets"][0],
                             baseline=next(iter(card["baselines"]), s["protocol"]["baseline"]),
                             config=digest([batch["sources"], j["argv"]]), seed=j.get("seed"),
                             requirement=kind, dependencies=card["dependencies"], mode=card["mode"],
                             when_success=condition, index=index, input=ref))
        group = {(r["requirement"], r["when_success"]) for r in rows if r["index"] == index}
        require(len(group) == 1, "separate optional and conditional batches")
    require(enrolled.keys() == cards.keys(), "every card needs a matrix entry")
    for cid, c in cards.items():
        seeds = [r["seed"] for r in rows if r["card"] == cid]
        sp = c["seed_protocol"]
        require(set(sp.get("seeds", seeds)) == set(seeds) and sp.get("n_seeds", len(seeds)) == len(seeds),
                "missing matrix seed")
        require(all(enrolled[d] < enrolled[cid] for d in c["dependencies"]), "order batches by dependency")
        if c["requirement"] == "required":
            require(all(cards[d]["requirement"] == "required" for d in c["dependencies"]), "optional dependency")
    for claim in plan["claims"]:
        if claim["primary"] and s["target"] != "pilot":
            require(any(r["claim"] == claim["id"] and r["requirement"] == "required"
                        and batches[r["index"]]["kind"] == "full" for r in rows), "missing main comparison")
            if "discovery" in s:
                require(any(r["claim"] == claim["id"] and r["requirement"] == "required"
                            and cards[r["card"]]["baselines"] == [s["protocol"]["baseline"]]
                            and r["mode"] != "ablation"
                            and batches[r["index"]]["kind"] == "full" for r in rows),
                        "include the selected baseline in the formal comparison")
    if s["target"] == "review_ready":
        import workflow_statistics
        rule = s["protocol"].get("statistics")
        workflow_statistics.validate(rule)
        require(not s["protocol"].get("formal") and rule["comparisons"] >= len(
            [c for c in cards.values() if c["evidence_label"] == "FORMAL_CLAIM_EVIDENCE"]),
            "register all formal comparisons")
    s["matrix"] = dict(plan=artifact(root, s["plan"]), batches=batches, rows=rows, roles=roles)


def coverage(s):
    rows = []
    receipts = {}
    for batch in s["batches"]:
        if batch["round"] != s["round"]:
            continue
        for j in batch["jobs"]:
            receipts[j["card_id"], j["seed"]] = j
    complete = set()
    for row in s["matrix"]["rows"]:
        j = receipts.get((row["card"], row["seed"]), {})
        active = row["requirement"] == "required" or row["when_success"] in complete
        status = j.get("status", "missing" if active else "not_applicable")
        rows.append(dict(row, applicable=active, status=status, source=j.get("manifest"), reason=j.get("reason")))
        if all(receipts.get((r["card"], r["seed"]), {}).get("status") == "success"
               for r in s["matrix"]["rows"] if r["card"] == row["card"]):
            complete.add(row["card"])
    missing = [r for r in rows if r["applicable"] and r["status"] != "success"]
    ready = [r["index"] for r in missing if r["status"] == "missing" and set(r["dependencies"]) <= complete]
    return dict(rows=rows, complete=not missing, remaining=len(missing), next_index=min(ready, default=None))


def next_batch(root, s):
    matrix = s["matrix"]
    verify(root, matrix["plan"])
    report = coverage(s)
    index = report["next_index"]
    require(index is not None, "no runnable matrix batch, check failed dependencies")
    for r in report["rows"]:
        if r["index"] == index:
            verify(root, r["input"])
    return dict(matrix["batches"][index], id=f"M{s['round']}_{index}_{len(s['batches'])}")


def bind(root, s, data):
    if "matrix" not in s:
        return
    matrix = s["matrix"]
    verify(root, matrix["plan"])
    for entry in matrix["batches"]:
        if entry["jobs"][0]["card_id"] == data["jobs"][0]["card_id"]:
            optional = any(r["card"] == entry["jobs"][0]["card_id"] and r["requirement"] == "optional"
                           for r in matrix["rows"])
            require(data["kind"] == entry["kind"] or
                    (entry["kind"] == "full" and optional and data["kind"] == "supplement"),
                    "only pre-registered optional cards can supplement")
            require(all(data.get(k) == entry.get(k) for k in
                        ("jobs", "gpu", "sources", "data", "split", "evaluation_units", "comparison")),
                    "batch differs from registered matrix")
            for row in matrix["rows"]:
                if row["card"] == entry["jobs"][0]["card_id"]:
                    verify(root, row["input"])
            return
    raise ValueError("unregistered batch")


def checkpoint(root, s, job, run_id, source, data, cap):
    from workflow_runs import paths
    prior = next(((b, j) for b in s["batches"] for j in b["jobs"] if j["id"] == run_id), None)
    require(prior and s.get("mandate") and cap, "checkpoint requires a registered managed training run")
    b, j = prior
    require(j["status"] == "failed" and b["snapshot"]["sha256"] == source["sha256"] and b["data"] == data
            and j["seed"] == job["seed"] and j["version"] == job["version"] and j["argv"] == job["argv"],
            "incompatible checkpoint source")
    folder = paths(j) / "products"
    refs = [artifact(root, (folder / name).as_posix()) for name in ("checkpoint.json", "model.bin", "rng.json")]
    info = read(verify(root, refs[0]))
    require(info["seed"] == j["seed"] and info["data"] == data["sha256"] and info["source"] == source["sha256"]
            and type(info["step"]) is int and j.get("resume_step", 0) < info["step"] < cap
            and info["model"] == refs[1]["sha256"] and info["rng"] == refs[2]["sha256"]
            and read(verify(root, refs[2])) and verify(root, refs[1]).stat().st_size, "invalid checkpoint")
    job.update(inputs=refs, resume_step=info["step"], resume_from=run_id)
