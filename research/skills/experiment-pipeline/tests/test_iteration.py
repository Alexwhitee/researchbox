import pytest
from scenario import Project, idea_run, ideas, load
import workflow_iteration as it
from workflow_state import locked


def prepare_discovery(p):
    p.event("baseline", baseline="配对重采样", metric="score", task="rank", source="fixture",
            failure="variance", reproduction="paired")
    folder = p.root / "ideas"
    idea_run.apply(folder, "init", dict(goal=p.out["goal"], resources="CPU"))
    idea_run.apply(folder, "position", ideas.position_input(folder))
    (p.root/"survey.md").write_text("R1 配对重采样")
    p.event("synthesis", idea_dir="ideas", report="survey.md", survey_refs=["R1"])
    return folder


def rank(p, candidates):
    folder = prepare_discovery(p)
    idea_run.apply(folder, "pool", dict(candidates=candidates))
    ideas.pool(folder, "search", ideas.QUERIES)
    assessment = {f"I{i+1}": dict(gap="variance", counterexample="bias", probe="paired", cost="10s", stop="no gain")
                  for i in range(len(candidates))}
    p.event("pool", idea_dir="ideas", order=list(assessment), reason="ranked", assessment=assessment)


def delegated(root):
    p = Project(root, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    rank(p, [ideas.IDEA])
    p.event("investigation", decision=ideas.keep("I1"))
    return p


def test_three_independent_receipts(tmp_path):
    p = delegated(tmp_path)
    with pytest.raises(ValueError, match="receipt"):
        it.verified(tmp_path, load(tmp_path))
    for i in (1, 2, 3):
        with locked(tmp_path) as s:
            assert it.reviewer(tmp_path, s)[0] == i
            it.review(tmp_path, s, i, ideas.review("I1", number=i))
    it.verified(tmp_path, load(tmp_path))
    (tmp_path / "report.md").write_text(ideas.report_text())
    assert p.event("eligible", report="report.md")["stage"] == "plan"


def test_iteration_limit_and_shared_balance(tmp_path):
    from scenario import workflow
    p = delegated(tmp_path)
    s = load(tmp_path)
    s["budget"]["consumed"]["wall_seconds"] = 14
    for i in range(3):
        s["batches"].append(dict(id=str(i), fingerprint=str(i), status="success", round=s["round"]))
        assert it.select(workflow, tmp_path, s, "weak", dict(method=str(i), cause="bias", prediction="less bias"))
        assert s["stage"] == "plan"
    assert not it.select(workflow, tmp_path, s, "weak", {})
    assert workflow.remaining(s)["wall_seconds"] == 286


def test_holdout_is_not_a_method_selection_signal(tmp_path):
    from scenario import workflow
    delegated(tmp_path)
    s = load(tmp_path)
    s["stage"] = "audit"
    s["batches"].append(dict(id="formal", kind="full", fingerprint="x", status="success", round=s["round"]))
    assert not it.select(workflow, tmp_path, s, "weak", dict(method="tune", cause="error", prediction="gain"))
    assert s["stage"] == "audit" and not s.get("iterations")


def test_cannot_change_question(tmp_path):
    p = Project(tmp_path, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    with pytest.raises(ValueError, match="commissioned"):
        rank(p, [ideas.IDEA, dict(ideas.IDEA, question="Another question")])


def test_switch_within_question(tmp_path):
    from scenario import workflow
    p = Project(tmp_path, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    rank(p, [ideas.IDEA, dict(ideas.IDEA, mechanism="contrast")])
    with locked(tmp_path) as s:
        workflow.advance_fallback(tmp_path, s, "pilot rejected")
    assert p.call()["selected_idea"] == "I2" and p.out["round"] == 2
    assert p.out["stage"] == "investigate" and p.out["status"] == "active"


def test_ready_target_rejects_self_supplied_search_evidence(tmp_path):
    delegated(tmp_path)
    with locked(tmp_path) as s:
        for number in (1, 2, 3):
            it.review(tmp_path, s, number, ideas.review(number=number))
        s["target"] = "review_ready"
        with pytest.raises(ValueError, match="citation network"):
            it.verified(tmp_path, s)


def test_discovery_resumes_and_rejects_skips_or_stale_evidence(tmp_path):
    p = Project(tmp_path, mode="auto", baseline_first=True)
    assert p.call()["next"] == "baseline"
    with pytest.raises(ValueError, match="expected discovery event: baseline"):
        p.event("pool")
    with pytest.raises(ValueError, match="missing baseline field"):
        p.event("baseline", baseline="name only")
    folder = prepare_discovery(p)
    assert p.call()["next"] == "pool"
    idea_run.apply(folder, "pool", dict(candidates=[ideas.IDEA]))
    with pytest.raises(ValueError, match="assess every candidate"):
        p.event("pool", idea_dir="ideas", order=["I1"])
    (tmp_path/"survey.md").write_text("changed")
    with pytest.raises(ValueError, match="changed input"):
        p.event("pool", idea_dir="ideas", order=["I1"])


def test_development_score_and_seed_drift(tmp_path):
    from scenario import workflow, write
    from workflow_state import artifact
    p = Project(tmp_path, mode="auto", baseline_first=True)
    s = load(p.root)
    s["protocol"] = dict(baseline="simple")
    path = tmp_path/"metrics.json"
    write(path, dict(n=10, baseline=1))
    job = dict(seed=42, metrics=artifact(tmp_path, path.name))
    batch = dict(kind="trial", data="dev", split="validation", units=None, jobs=[job], fingerprint="test")
    workflow.comparison.record_development(tmp_path, s, batch, "reject")
    workflow.comparison.check_development(s, batch)
    with pytest.raises(ValueError, match="split and seeds"):
        workflow.comparison.check_development(s, dict(batch, jobs=[dict(job, seed=43)]))
    write(path, dict(n=10, baseline=0))
    job["metrics"] = artifact(tmp_path, path.name)
    with pytest.raises(ValueError, match="baseline or sample count"):
        workflow.comparison.record_development(tmp_path, s, batch, "support")
