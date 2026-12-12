import pytest
from scenario import Project, load, read


@pytest.mark.parametrize("target", ["survey", "ideas", "plan", "analysis"])
def test_A03_early_endpoints(tmp_path, target):
    p = Project(tmp_path, target=target)
    if target == "survey":
        (tmp_path / "survey.md").write_text("initial investigation")
        p.event("survey", report="survey.md")
    elif target == "ideas":
        p.pool()
    elif target == "plan":
        p.prepare()
    else:
        p.full()
        p.analyze(complete=False, supplement=True)
    assert p.out["status"] == "finished"
    assert not (tmp_path / "paper.md").exists()
    if target != "analysis":
        assert not (tmp_path / "src").exists()


def test_A04_prefer_author_choice(tmp_path):
    p = Project(tmp_path)
    p.pool(two=True)
    p.answer("I2", backups=["I1"])
    p.research("I2")
    p.plan()
    assert p.out["selected_idea"] == "I2"
    assert p.out["backup_ideas"] == ["I1"]
    assert read(tmp_path / "experiment_cards.json")["claims"][0]["id"] == "C1"
    assert load(tmp_path)["decisions"][1]["choice"] == "I2"


def test_A05_only_self_review(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.pool()
    with pytest.raises(ValueError, match="eligible"):
        p.research(channel="self-review")
    p.event("fallback", reason="independent review unavailable")
    assert not p.prompts and p.out["status"] == "finished"


def test_A06_G2_even_with_complete_resources(tmp_path):
    p = Project(tmp_path, mode="manual")
    p.pool()
    p.answer("I1")
    p.research()
    p.plan()
    assert p.out["pending_decision"]["gate"] == "G2"
    for action in ("implement", "worktree", "setup", "dispatch"):
        with pytest.raises(ValueError):
            p.call("check", action=action)
    assert not (tmp_path / "src").exists() and not (tmp_path / "runs").exists()
    p.answer("implement")
    p.implement()
    assert p.out["status"] == "finished" and not (tmp_path / "runs").exists()


def test_A07_changed_resources_and_heldout(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    before = p.out["checks"]
    p.event("change", kind="resources", reason="cache available")
    p.plan()
    assert p.out["checks"] == before
    p.event("implementation")
    p.event("change", kind="batch", reason="reuse existing pilot")
    with pytest.raises(ValueError, match="independent"):
        p.event("batch", **dict(p.spec(2), data="val.json"))
    with pytest.raises(ValueError, match="outside"):
        p.event("batch", **dict(p.spec(2), data="other.json"))


@pytest.mark.parametrize("verdict", ["reject", "inconclusive"])
def test_A08_non_supportive_pilot(tmp_path, verdict):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial(verdict=verdict)
    assert p.out["status"] == "finished" and len(load(tmp_path)["batches"]) == 1


def test_A09_no_silent_continue(tmp_path):
    p = Project(tmp_path)
    p.prepare()
    p.trial()
    p.event("batch", **p.spec(2))
    pending = p.out["pending_decision"]
    assert p.call("resume")["pending_decision"] == pending
    with pytest.raises(ValueError):
        p.answer("continue")
    with pytest.raises(ValueError):
        p.execute(2)
    p.answer("decline")
    assert p.out["status"] == "finished" and len(load(tmp_path)["batches"]) == 1


def test_A14_reuse_explicit_G4(tmp_path):
    p = Project(tmp_path, mode="manual")
    p.full()
    p.analyze(complete=False, supplement=True)
    preview = p.out["pending_decision"]["preview"]
    with pytest.raises(ValueError, match="scope"):
        p.call("decide", id=p.out["pending_decision"]["id"], choice="supplement", reason="changed",
               approve_batch="unapproved")
    p.answer("supplement", approve_batch=preview["approve_batch"])
    assert p.out["stage"] == "dispatch"
    p.execute(3)
    p.analyze()
    p.answer("write")
    assert p.prompts == ["G1", "G2", "G3", "G4", "G4"]


@pytest.mark.parametrize("choice", ["supplement", "improve"])
def test_A15_intention_does_not_approve(tmp_path, choice):
    p = Project(tmp_path, mode="manual")
    p.full()
    p.analyze(complete=False)
    p.answer(choice)
    assert p.out["stage"] == choice
    with pytest.raises(ValueError):
        p.execute(3)
    if choice == "supplement":
        p.event("batch", **p.spec(3))
        assert p.out["pending_decision"]["gate"] == "G3"
    else:
        p.event("change", kind="protocol", reason="fix confounded design")
        assert p.out["stage"] == "plan" and not p.out["checks"]


def test_A18_A24_no_method_change_or_endless_repeats(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze(complete=False, supplement=True)
    p.execute(3)
    p.analyze(complete=False, supplement=True)
    assert not p.prompts and p.out["status"] == "finished"
    assert len(load(tmp_path)["batches"]) == 3
    assert (tmp_path / "outputs/experiment-pipeline/handoff.md").is_file()


def test_A21_combined_trial_only(tmp_path):
    p = Project(tmp_path, limits={})
    p.prepare(trial_grant=True)
    assert p.out["budget"]["limits"]["wall_seconds"] == 900
    p.trial()
    p.event("batch", **p.spec(2))
    with pytest.raises(ValueError):
        p.answer("approve")
    p.answer("approve", limits={"wall_seconds": 1000}, authorize_full=True)
    assert p.execute(2)["status"] == "success"


@pytest.mark.parametrize("mode", ["default", "auto"])
def test_A22_A23_missing_budget(tmp_path, mode):
    p = Project(tmp_path, mode=mode, limits={})
    p.prepare()
    assert p.prompts == (["G1"] if mode == "default" else [])
    assert p.out["status"] == "finished"
    assert not (tmp_path / "src").exists() and not (tmp_path / "runs").exists()


def test_A29_delegated_G4_human_G3(tmp_path):
    p = Project(tmp_path, mode="auto", human_gates=["G3"])
    p.full()
    p.analyze(complete=False, supplement=True)
    assert p.out["pending_decision"]["gate"] == "G3"
    assert len(load(tmp_path)["batches"]) == 2


def test_fallback_uses_explicit_order_and_parks_failed_choice(tmp_path):
    p = Project(tmp_path)
    p.pool(two=True)
    p.answer("I1", backups=["I2"])
    p.event("fallback", reason="prior work already covers I1")
    p.research("I2")
    assert p.out["selected_idea"] == "I2" and p.out["stage"] == "plan"
    assert p.prompts == ["G1"]


def test_A14_G4_only_rechecks_changed_concrete_authorization(tmp_path):
    p = Project(tmp_path, human_gates=["G4"])
    p.full()
    p.analyze(complete=False, supplement=True)
    p.answer("supplement", approve_batch=p.out["pending_decision"]["preview"]["approve_batch"])
    p.event("change", kind="batch", supplement=True, reason="new setting needs more compute")
    assert p.out["stage"] == "audit"
    with pytest.raises(ValueError):
        p.event("batch", **p.spec(4))
    assert not (tmp_path / "runs/E0003").exists()


def test_explicit_prohibitions_win_over_automatic_mode(tmp_path):
    from scenario import SCOPE
    p = Project(tmp_path / "restricted", mode="auto", scope=dict(SCOPE, forbid=["pilot"]))
    p.prepare()
    with pytest.raises(ValueError, match="scope"):
        p.event("batch", **p.spec(1))
    assert not (p.root / "runs").exists()
    p = Project(tmp_path / "analysis", mode="auto", scope=dict(SCOPE, forbid=["write"]))
    p.full()
    p.analyze()
    assert p.out["status"] == "finished" and not p.prompts
    assert not (p.root / "paper.md").exists()
    assert (p.root / "outputs/experiment-pipeline/handoff.md").exists()
