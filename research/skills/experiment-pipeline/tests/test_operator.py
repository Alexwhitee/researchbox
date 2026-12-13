import pytest
from scenario import Project, load, read, write


def test_read_and_takeover(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    old = load(tmp_path)
    result = p.call("task", kind="read", skill="result-audit", files=["val.json"])
    assert read(tmp_path / result["snapshot"] / "val.json") == [2, 4]
    assert load(tmp_path) == old
    assert p.call("task", kind="code", skill="experiment-run")["status"] == "paused"
    assert p.call("mode", mode="auto")["status"] == "paused"
    assert p.call("resume")["stage"] == "trial"
    assert not p.out["checks"]


def test_manual_pending_not_lost(tmp_path):
    p = Project(tmp_path)
    p.pool()
    pending = p.out["pending_decision"]
    assert p.call("mode", mode="auto")["pending_decision"] == pending
    assert p.answer("I1")["stage"] == "investigate"
    assert p.call("mode", mode="manual")["status"] == "paused"
    assert p.out["human_gates"] == ["G1", "G2", "G3", "G4"]


def test_explicit_upgrade(tmp_path):
    from workflow_state import locked
    p = Project(tmp_path)
    with locked(tmp_path.resolve()) as s:
        s.pop("controls_version")
    old = read(tmp_path / ".researchbox/workflow.json")
    result = p.call("upgrade")
    assert read(tmp_path / result["upgrade_backup"]) == old
    assert p.call("upgrade")["revision"] == result["revision"]


def test_delivery_is_not_exit_code(tmp_path):
    p = Project(tmp_path, target="draft", mode="auto", limits={})
    p.prepare()
    assert p.out["delivery_type"] == "plan" and not p.out["target_met"]
    assert p.out["termination_reason"] and p.out["remaining_work"] == ["draft"]


def test_budget_authority(tmp_path):
    p = Project(tmp_path)
    with pytest.raises(ValueError, match="authorization"):
        p.event("change", kind="budget", limits={"wall_seconds":400}, reason="extra")
    p.call("pause")
    assert p.call("authorize", limits={"wall_seconds":400}, reason="new grant")["budget"]["limits"]["wall_seconds"] == 400


def test_paused_past_deadline(tmp_path):
    from workflow_state import locked
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.event("batch", **p.spec(1))
    with locked(tmp_path.resolve()) as s:
        b = s["batches"][-1]
        s["stage"] = b["status"] = "running"
        s["budget"]["reserved"] = b["cost"].copy()
        s["scope"]["deadline_epoch"] = 1
    p.call("pause")
    assert p.call("reconcile")["status"] == "paused"
    assert p.out["batch"]["jobs"][0]["status"] == "cancelled"
    assert p.call("resume")["budget"]["reserved"]["wall_seconds"] == 0
    assert p.out["stage"] == "verify"


def test_no_unsandboxed_fallback(monkeypatch):
    import workflow_sandbox
    monkeypatch.setattr(workflow_sandbox.shutil, "which", lambda name: None)
    with pytest.raises(ValueError, match="bubblewrap"):
        workflow_sandbox.base_command()
