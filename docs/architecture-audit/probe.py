"""Run in an offline throwaway copy at 695e076. No external models or real data."""

import sys
import tempfile
import json
from pathlib import Path

base = Path(sys.argv[1]).resolve()
skills = base / "research/skills"
sys.path[:0] = [
    str(skills / p)
    for p in [
        "experiment-pipeline/tests",
        "result-audit/scripts",
        "paper-reproduction/scripts",
    ]
]
from scenario import Project, read, write, load, claim_ledger
import comparison_audit
import ledger_map
from workflow_policy import rows

temp = tempfile.TemporaryDirectory()
root = Path(temp.name).resolve()


def observe(label, **values):
    print(json.dumps(dict(case=label, **values), ensure_ascii=False), flush=True)


def attempt(fn):
    try:
        x = fn()
        return x.get("stage", "ok") if isinstance(x, dict) else "ok"
    except (ValueError, OSError, KeyError, TypeError, IndexError) as e:
        return "reject " + str(e)[:180]


for kind in (
    "code",
    "resources",
    "protocol",
    "budget",
    "direction",
    "presentation",
    "mode",
    "stop",
):
    p = Project(root / kind, mode="auto")
    p.prepare()
    p.call("stop" if kind == "stop" else "pause")
    val = attempt(
        lambda: p.event(
            "change",
            kind="code" if kind == "stop" else kind,
            reason="fixture",
            **({"limits": {"wall_seconds": 300}} if kind == "budget" else {}),
        )
    )
    s = p.call()
    dispatch = "none"
    if kind in ("code", "stop", "budget"):
        dispatch = attempt(lambda: p.event("batch", **p.spec(1)))
        if dispatch == "dispatch":
            dispatch = p.execute(1)["status"]
    observe(
        "pause-" + kind,
        status=s["status"],
        change=val,
        job=dispatch,
        receipts=len(list(p.root.rglob("run_manifest.json"))),
    )
p = Project(root / "ref", mode="auto")
p.full()
p.analyze()
out = p.out
p.draft()
for f in ["paper.md", "links.csv", "ms.csv"]:
    path = p.root / f
    orig = path.read_bytes()
    path.write_text("changed after approval")
    observe("resume-" + f, stage=p.call("resume")["stage"], hash_changed=True)
    path.write_bytes(orig)
for verdict, integrity, etype, rev in [
    ("yes", "pass", "real_gt", ""),
    ("yes", "warn", "real_gt", ""),
    ("yes", "unavailable", "real_gt", ""),
    ("yes", "pass", "synthetic_proxy", "proxy only"),
    ("partial", "pass", "real_gt", ""),
    ("partial", "pass", "real_gt", "narrow"),
    ("yes", "fail", "real_gt", ""),
    ("no", "pass", "real_gt", ""),
]:
    p.event("change", kind="result", reason="new audit")
    res = attempt(
        lambda: p.analyze(
            evidence_pointer=out["writable"]["C1"]["pointer"],
            verdict=verdict,
            integrity_status=integrity,
            eval_type=etype,
            revision=rev,
            reason="test",
        )
    )
    row = rows(p.root / "claim-ledger.csv")[0]
    errors, warnings = claim_ledger.validate([row], p.root, precise=True)
    s = load(p.root)
    observe(
        "ceilings",
        fields=[verdict, integrity, etype, rev],
        errors=errors,
        warnings=warnings,
        contract=ledger_map.status_of(row)[0],
        managed=res,
        scope=s.get("writable", {}).get("C1", {}).get("wording"),
    )
p = Project(root / "reverse", mode="auto")
p.prepare()
p.trial()
write(p.root / "test.json", [0, 0])
p.event("batch", **p.spec(2))
p.execute(2)
p.analyze()
observe(
    "reversal",
    raw=read(p.root / p.out["batch"]["jobs"][0]["metrics"]["path"]),
    permitted=p.out["writable"]["C1"]["wording"],
    delivery=attempt(p.draft),
)
p = Project(root / "overlap", mode="auto")
p.prepare()
p.trial()
(p.root / "test.json").write_text("[2,4]")
p.event("batch", **p.spec(2))
p.execute(2)
observe(
    "overlap",
    same_values=read(p.root / "test.json") == read(p.root / "val.json"),
    analysis=attempt(p.analyze),
)
p = Project(root / "key", mode="auto")
p.full()
p.analyze()
p.out["writable"]["C1"]["pointer"] = (
    p.out["writable"]["C1"]["pointer"].split("#")[0] + "#baseline"
)
observe(
    "draft-wrong-key",
    stored=load(p.root)["writable"]["C1"]["pointer"].split("#")[-1],
    ms="baseline",
    delivery=attempt(p.draft),
)
p = Project(root / "phrase", mode="manual")
p.full()
p.analyze(verdict="partial", revision="Only in setting A")
p.answer("write")
observe(
    "scope-suffix",
    delivery=attempt(
        lambda: p.draft(
            "Only in setting A, and the improvement extends to every setting", "partial"
        )
    ),
)
p = Project(root / "thesis", mode="auto", paper="thesis")
p.full()
p.analyze()
(p.root / "paper.md").write_text("Unsupported synthetic statement. Score 999.")
observe(
    "thesis-delivery",
    delivery=attempt(
        lambda: p.event(
            "draft",
            draft="paper.md",
            integrity_checked=True,
            citations_checked=True,
            statistics_checked=True,
        )
    ),
)
p = Project(root / "paired", mode="auto")
p.full()
j = p.out["batch"]["jobs"][0]
m = j["manifest"]["path"]
raw = j["metrics"]["path"]
(p.root / "units.csv").write_text("unit_id\na\nb\n")
arm = dict(
    manifest=m,
    results=raw,
    controls=dict(dataset_version="v1", metric_definition="match", tuning_budget=0),
)
spec = dict(
    claim_id="C1",
    experiment_id="E0002",
    purpose="final",
    metric="accuracy",
    evaluation_split="test",
    evaluation_units="units.csv",
    selection_sets=[],
    frozen_at="2000-01-01T00:00:00+00:00",
    baseline=arm,
    candidate=arm,
)
write(p.root / "spec.json", spec)
r = comparison_audit.compare(p.root / "spec.json", p.root)
observe(
    "paired",
    kinds=[a["kind"] for a in read(p.root / m)["artifacts"]],
    eligible=r["eligible_for_formal"],
    findings=r["findings"][:2],
)
p = Project(root / "stale", mode="auto")
p.full()
p.analyze()
p.draft()
p.event("change", kind="result", reason="correct")
observe(
    "correction",
    stage=p.out["stage"],
    where=p.out.get("impact_locations"),
    writable=p.out["writable"],
)
p = Project(root / "deadline", mode="auto")
p.prepare()
p.trial()
p.event("batch", **p.spec(2))
p.event("change", kind="budget", limits={"wall_seconds": 2}, reason="reduce")
observe(
    "budget-cut",
    dispatch=attempt(lambda: p.execute(2)),
    receipts=len(list(p.root.rglob("run_manifest.json"))),
)
import run_agent


class Fake:
    def __init__(self, kind):
        self.kind = kind

    def complete(self, *args):
        if self.kind == "offline":
            raise OSError("mock offline")
        return dict(
            model="other" if self.kind == "model" else "mock",
            usage={}
            if self.kind == "usage"
            else dict(input_tokens=120, output_tokens=20),
            content=[],
        )


repo = root / "mock"
repo.mkdir()
(repo / "README.md").write_text("python -V")
task = dict(
    goal="test",
    commands={"demo": dict(documented_command="python -V", argv=["python", "-V"])},
    required_commands=["demo"],
)
for kind in ["offline", "usage", "model", "empty"]:
    s = run_agent.run(
        task,
        repo,
        root / ("mock-" + kind),
        dict(model="mock", fingerprint="mock", provider="anthropic"),
        Fake(kind),
    )
    observe(
        "mock-" + kind,
        status=s["status"],
        calls=s["model_calls"],
        tools=s["tool_calls"],
        complete=s["usage_complete"],
        pending=s.get("model_pending"),
    )
