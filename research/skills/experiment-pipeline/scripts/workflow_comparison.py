"""Project-wide validation contracts and reviewed, comparable trial results."""
import math
from pathlib import Path
from statistics import mean

from workflow_data import dataset
from workflow_evidence import metric
from workflow_state import artifact, digest, local, log, read, require, verification_hash, verify
from workflow_workspace import idea_key


def active(s):
    return s.get("comparisons", {}).get(s.get("comparison"))


def register(root, s, data):
    require(s["stage"] in ("survey", "investigate", "plan", "implement", "trial")
            and not s.get("grant"), "freeze comparison before a trial; re-plan to revise it")
    names = data["evaluator_sources"]
    argv = data["argv"]
    require(isinstance(names, list) and names and all(isinstance(name, str) for name in names)
            and len(names) == len(set(names)), "declare exact evaluator sources")
    require(isinstance(argv, list) and len(argv) >= 5 and all(isinstance(arg, str) for arg in argv)
            and argv[0] == "python" and argv[1] in names and argv[1].endswith(".py")
            and argv[1] in s["scope"].get("commands", [])
            and all(argv.count(arg) == 1 for arg in ("{data}", "{metrics}", "{seed}"))
            and all(not Path(arg).is_absolute() and ".." not in Path(arg).parts and "://" not in arg for arg in argv),
            "freeze an authorized evaluator command with data, metrics and seed placeholders")
    split = data.get("split", "validation")
    require(split in ("validation", "dev", "val", "pilot"), "comparison must use validation data")
    paths = {data["data"]}
    if "evaluation_units" in data:
        paths.add(data["evaluation_units"])
    require(paths <= set(s["scope"].get("data", [])) and not paths.intersection(names)
            and data["baseline"] not in names, "comparison inputs outside authorized data scope or overlap with code")
    source = artifact(root, data["data"])
    units = artifact(root, data["evaluation_units"]) if "evaluation_units" in data else None
    require(local(root, source["path"]).stat().st_size > 0, "empty comparison data")
    identity, ids = dataset(root, source, units)
    primary = data["metric"]
    require(isinstance(primary, str) and primary.strip() and primary != "baseline"
            and data["direction"] in ("higher", "lower") and data.get("scale", "raw") in ("raw", "fraction")
            and isinstance(data["unit"], str) and data["unit"].strip(), "declare comparison metric, direction and unit")
    baseline = artifact(root, data["baseline"])
    rows = read(verify(root, baseline))["runs"]
    require(isinstance(rows, list) and rows, "register a baseline result for each seed")
    scores = {}
    for row in rows:
        seed, n = row["seed"], row["n"]
        value = metric(row, primary)
        require(type(seed) is int and str(seed) not in scores and type(n) is int and n > 0
                and (not ids or n == len(ids)), "invalid baseline seed or validation sample count")
        scores[str(seed)] = dict(score=value, n=n)
    require(len({value["n"] for value in scores.values()}) == 1, "baseline seeds must use the same sample count")
    record = dict(data=source, units=units, data_identity=identity, split=split, baseline=baseline,
                  scores=scores, metric=primary, direction=data["direction"], unit=data["unit"],
                  scale=data.get("scale", "raw"), aggregation="mean", argv=argv,
                  evaluator={name: artifact(root, name) for name in names})
    key = digest(record)
    if key != s.get("comparison"):
        require(not s.get("comparison") or data.get("replace") is True,
                "set replace=true to register a new comparison version")
        log(s, "comparison", "human", key, data["reason"], key)
        s.setdefault("comparisons", {})[key] = record
        s["comparison"] = key


def check(root, s, spec, file_hash=None):
    key = spec.get("comparison")
    if not key:
        return
    require(key == s.get("comparison"), "comparison version changed; prepare a new batch")
    fixed = active(s)
    require(spec["comparison_idea"] == owner(s), "comparison belongs to a different idea")
    require(spec["data"] == fixed["data"] and spec["units"] == fixed["units"] and spec["split"] == fixed["split"],
            "comparison requires the frozen validation split and data")
    require(all(s["protocol"].get(k, default) == fixed[k]
                for k, default in (("metric", None), ("direction", None), ("unit", None), ("scale", "raw"))),
            "comparison metric, direction, unit or scale differs from the frozen contract")
    jobs = spec["jobs"]
    require(len({job["card_id"] for job in jobs}) == 1 and len(jobs) == len(fixed["scores"])
            and {str(job["seed"]) for job in jobs} == fixed["scores"].keys()
            and all(job["argv"] == fixed["argv"] for job in jobs),
            "comparison requires one card, the frozen command and exactly the baseline seeds")
    require(all(spec["snapshot"]["files"].get(name) == item["sha256"]
                for name, item in fixed["evaluator"].items()), "comparison evaluator differs from the frozen version")
    hash_ref = file_hash or verification_hash()
    verify(root, fixed["baseline"], hash_ref)
    if fixed["units"]:
        verify(root, fixed["units"], hash_ref)
    hash_ref.finish()


def check_development(s, spec):
    frozen = s.get("development")
    if not frozen or spec["kind"] not in ("pilot", "trial"):
        return
    require(all(spec[k] == frozen[k] for k in ("data", "units", "split"))
            and sorted(str(j["seed"]) for j in spec["jobs"]) == sorted(frozen["scores"]),
            "keep the original development data, split and seeds across ideas")


def record_development(root, s, batch, outcome):
    if "discovery" not in s or batch["kind"] == "smoke":
        return
    scores = {}
    for job in batch["jobs"]:
        result = read(verify(root, job["metrics"]))
        seed = str(job["seed"])
        require(seed not in scores, "use one development comparison per seed")
        scores[seed] = dict(n=result["n"], baseline=metric(result, "baseline"))
    record = dict(data=batch["data"], units=batch["units"], split=batch["split"], scores=scores)
    require(s.setdefault("development", record) == record, "development baseline or sample count changed")
    log(s, "development", "system", outcome, s["protocol"]["baseline"], batch["fingerprint"])


def record_result(root, s, batch, outcome):
    if not batch.get("comparison"):
        return
    fixed = s["comparisons"][batch["comparison"]]
    values, baselines = [], []
    for job in batch["jobs"]:
        obj = read(verify(root, job["metrics"]))
        baseline = fixed["scores"][str(job["seed"])]
        require(obj["n"] == baseline["n"] and metric(obj, "baseline") == baseline["score"],
                "comparison result differs from the frozen baseline score or sample count")
        values.append(metric(obj, fixed["metric"]))
        baselines.append(baseline["score"])
    score, baseline_score = mean(values), mean(baselines)
    delta = (score - baseline_score) * (1 if fixed["direction"] == "higher" else -1)
    require(math.isfinite(delta), "invalid comparison delta")
    batch["comparison_result"] = dict(score=score, baseline_score=baseline_score, delta=delta, verdict=outcome)


def rankings(s):
    groups = {version: {} for version in s.get("comparisons", {})}
    for batch in s["batches"]:
        result = batch.get("comparison_result")
        if result:
            owner = batch["comparison_idea"]
            groups[batch["comparison"]][owner["key"]] = dict(
                result, idea_id=owner["id"], idea_key=owner["key"], batch=batch["id"],
                manifests=[job["manifest"] for job in batch["jobs"]],
            )
    return {version: sorted(rows.values(), key=lambda row: -row["delta"]) for version, rows in groups.items()}


def owner(s):
    key = idea_key(s)
    require(key, "select an idea before running a comparison")
    return dict(key=key, id=s["selected_idea"])
