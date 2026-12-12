"""Use only the repository's synthetic data; never call a provider."""

from pathlib import Path
import tempfile
import sys
import json

rootdir = tempfile.TemporaryDirectory()
root = Path(rootdir.name).resolve()
sys.path.insert(
    0, str(Path(sys.argv[1]).resolve() / "research/skills/experiment-pipeline/tests")
)
from scenario import Project, SCOPE, idea_run, ideas, load, CHECKS


def note(case, **v):
    print(json.dumps(dict(case=case, **v), ensure_ascii=False), flush=True)


def attempt(fn):
    try:
        return fn().get("stage", "ok")
    except ValueError as e:
        return "reject: " + str(e)[:110]


for n, channel in [(1, "peer"), (3, "peer"), (1, "self-review"), (3, "self-review")]:
    p = Project(root / f"{n}-{channel}", mode="auto")
    p.pool()
    folder = p.root / "ideas"
    if n == 1:
        idea_run.apply(folder, "update", dict(tasks=[ideas.TASK]))
    idea_run.apply(folder, "decide", ideas.keep())
    for j in range(n):
        s = idea_run.apply(
            folder, "review", ideas.review(number=j + 1, channel=channel)
        )
    note(
        "reviews",
        rounds=n,
        channel=channel,
        unique_findings=1,
        eligible=s["claim_eligible"],
    )
for count in [1, 2, 3, 7, 8]:
    f = root / str(count)
    idea_run.apply(f, "init", dict(goal="study", resources="offline"))
    idea_run.apply(f, "position", ideas.position_input(f))
    note(
        "pool",
        count=count,
        result=attempt(
            lambda: idea_run.apply(
                f,
                "pool",
                dict(
                    candidates=[
                        dict(
                            ideas.IDEA, source="generated", question="variant " + str(i)
                        )
                        for i in range(count)
                    ]
                ),
            )
        ),
    )
p = Project(root / "repair", mode="auto", scope=dict(SCOPE, repair=True))
p.prepare('raise RuntimeError("fixture failure")')
for i, issue in enumerate(
    ["fixture failure", "fixture failure", "fixture failure", "same fixture failure"]
):
    if i < 3:
        p.event("batch", **dict(p.spec(1), id=f"B{i + 1}"))
        p.execute(i + 1)
    note(
        "patch",
        i=i + 1,
        issue=issue,
        result=attempt(
            lambda: p.event(
                "repair",
                action="patch",
                cause="implementation",
                reason="retry mock",
                issue=issue,
            )
        ),
    )
p = Project(root / "gap", mode="auto")
p.full()
p.analyze(complete=False, supplement=True)
p.execute(3)
p.analyze(complete=False, supplement=False)
for missing in ["other setting", "another setting"]:
    p.event("change", kind="result", reason="review")
    note(
        "repeat",
        missing=missing,
        result=attempt(
            lambda: p.event(
                "analysis",
                ledger="claim-ledger.csv",
                audit="audit.md",
                summary="need same experiment",
                checks={"C1": dict(CHECKS, minimum_met=False)},
                supplement=dict(
                    p.spec(4),
                    same_method=True,
                    new_information=True,
                    gap=dict(
                        claim_id="C1", missing=missing, changes_if="survives shift"
                    ),
                ),
            )
        ),
    )
p = Project(root / "absence", mode="auto")
p.full()
p.analyze()
p.event("change", kind="result", reason="rerun checks")
(p.root / "audit.md").write_text("x")
for key in [*CHECKS, "all"]:
    if load(p.root)["stage"] != "audit":
        p.event("change", kind="result", reason="ablation")
    proof = dict(CHECKS)
    proof.pop(key, None)
    state = p.event(
        "analysis",
        ledger="claim-ledger.csv",
        audit="audit.md",
        summary="fixture",
        checks={"C1": proof},
    )
    note(
        "field",
        omit=key if key != "all" else None,
        stage=state["stage"],
        writable=bool(state["writable"]),
    )
p = Project(root / "dual", mode="auto")
p.full()
p.analyze()
p.draft()
(p.root / "PIPELINE.md").write_text("user notes only")
note(
    "dual",
    resume=p.call("resume")["stage"],
    log_restored="<!--" in (p.root / "PIPELINE.md").read_text(),
)
p = Project(root / "grant")
p.prepare()
p.trial()
p.event("batch", **p.spec(2))
event = dict(choice="approve", reason="same reply", id=p.out["pending_decision"]["id"])
other = Project(root / "other")
other.prepare()
other.trial()
other.event("batch", **other.spec(2))
note(
    "decision",
    cross=attempt(lambda: other.call("decide", **event)),
    first=attempt(lambda: p.call("decide", **event)),
    again=attempt(lambda: p.call("decide", **event)),
    approved=len([x for x in load(p.root)["decisions"] if x["gate"] == "G3"]),
)
