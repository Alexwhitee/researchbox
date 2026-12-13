import pytest
from scenario import Project, workflow, load, read


def test_full_backup_restore_and_tampering(tmp_path):
    root = tmp_path/"study"
    p = Project(root, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    (root/".env").write_text("excluded")
    out = p.call("backup", path=str(tmp_path/"saved"))
    assert not (tmp_path/"saved/project/.env").exists()
    with pytest.raises(ValueError, match="missing original"):
        p.call("restore", **out)
    root.rename(tmp_path/"original")
    with pytest.raises(ValueError, match="wrong project"):
        workflow.apply(tmp_path/"other", "restore", out)
    status = p.call("restore", **out)
    assert status["target_met"] and p.call()["target_met"]
    assert load(root)["budget"] == load_same_location(tmp_path/"original")["budget"]
    root.rename(tmp_path/"restored")
    (tmp_path/"saved/project/test.json").write_text("changed")
    with pytest.raises(ValueError, match="changed input"):
        p.call("restore", **out)
    assert not root.exists()


def load_same_location(path):
    return read(path/".researchbox/workflow.json")


def test_active_restore_is_paused(tmp_path):
    root = tmp_path/"study"
    root.mkdir()
    workflow.apply(root, "start", dict(goal="x", billing="fixed", prepare_only=True))
    workflow.apply(root, "report")
    assert (root/"outputs/experiment-pipeline/delivery.json").exists()
    assert list((root/".researchbox/checkpoints").glob("*.json"))
    backup = workflow.apply(root, "backup", dict(path=str(tmp_path/"saved")))
    root.rename(tmp_path/"first")
    assert workflow.apply(root, "restore", backup)["status"] == "paused"
