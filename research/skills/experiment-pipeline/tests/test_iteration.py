import pytest
from scenario import Project, idea_run, ideas, load
import workflow_iteration as it
from workflow_state import locked


def delegated(root):
    p = Project(root, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    p.pool()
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


def test_cannot_change_question(tmp_path):
    p = Project(tmp_path, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    with pytest.raises(ValueError, match="commissioned"):
        p.pool(two=True)


def test_switch_within_question(tmp_path):
    from scenario import workflow
    p = Project(tmp_path, mode="auto", goal=ideas.IDEA["question"])
    p.call("start", prepare_only=True, billing="fixed")
    folder = tmp_path / "ideas"
    idea_run.apply(folder, "init", dict(goal=p.out["goal"], resources="CPU"))
    idea_run.apply(folder, "position", ideas.position_input(folder))
    idea_run.apply(folder, "pool", dict(candidates=[ideas.IDEA, dict(ideas.IDEA, mechanism="contrast")]))
    p.event("pool", idea_dir="ideas", order=["I1", "I2"], reason="ranked")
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
