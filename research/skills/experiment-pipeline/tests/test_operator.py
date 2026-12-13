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
