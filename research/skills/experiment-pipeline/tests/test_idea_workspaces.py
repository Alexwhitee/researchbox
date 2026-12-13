import pytest

from scenario import CPU, SCOPE, TRIAL, Project, load, read, write
from workflow_state import locked
import workflow_workspace as workspaces
from workflow_workspace import git, idea_key


def project_at_implementation(root, *, authorize=True, fallback=12):
    git(root, "init", "-b", "main")
    (root / "src").mkdir()
    (root / "src/eval.py").write_text(CPU)
    git(root, "add", "src/eval.py")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "baseline")
    p = Project(root, scope=dict(SCOPE, worktree=authorize))
    p.pool(two=True)
    p.answer("I1", backups=["I2"], fallback_budget={"wall_seconds": fallback})
    p.research()
    p.plan()
    assert git(root, "branch", "--list") == "* main"
    return p


def record_sources(p, source, *, score):
    source.write_text(CPU.replace("score = sum(data) / len(data)", f"score = {score}"))
    write(p.root / "val.json", [2, 4])
    p.event("implementation")


def test_rejected_idea_switches_on_shared_budget_and_returns_to_original_worktree(tmp_path):
    p = project_at_implementation(tmp_path)
    baseline = git(tmp_path, "rev-parse", "HEAD")
    with pytest.raises(ValueError, match="create the selected idea workspace"):
        p.call("check", action="implement")
    workspace = p.call("workspace")["workspace"]
    assert p.call("workspace")["workspace"] == workspace
    i1 = tmp_path / workspace["path"]
    (i1 / "i1-only.txt").write_text("first idea\n")
    git(i1, "add", "i1-only.txt")
    git(i1, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "implement I1")
    i1_head = git(i1, "rev-parse", "HEAD")
    git(tmp_path, "-c", "user.name=Test", "-c", "user.email=test@example.com", "cherry-pick", i1_head)
    record_sources(p, i1 / "src/eval.py", score=0)
    p.event("batch", **p.spec(1))
    with pytest.raises(ValueError, match="reconcile"):
        p.event("switch_idea", idea_id="I2", reason="still approved")
    job = p.execute(1)
    manifest = read(tmp_path / job["manifest"]["path"])
    assert manifest["idea"]["idea_id"] == "I1"
    assert manifest["idea"]["base_sha"] == baseline and manifest["idea"]["dirty"]
    assert manifest["code_identity"]["commit"] == i1_head
    p.event("trial", **dict(TRIAL, verdict="reject"))
    assert p.out["selected_idea"] == "I2" and p.out["stage"] == "investigate" and not p.out["checks"]
    assert p.out["budget"]["consumed"]["wall_seconds"] > 0

    p.research("I2")
    p.plan()
    i2 = tmp_path / p.call("workspace")["workspace"]["path"]
    assert git(i2, "rev-parse", "HEAD") == baseline
    assert not (i2 / "i1-only.txt").exists()
    assert (i2 / "src/eval.py").read_text() == CPU
    record_sources(p, i2 / "src/eval.py", score=3)
    p.event("batch", **dict(p.spec(1), id="B2"))
    p.call("dispatch", batch="B2")
    balance = p.out["fallback"]["remaining"]["wall_seconds"]
    assert 0 < balance < 12
    p.event("trial", **dict(TRIAL, verdict="inconclusive", probe="one check"))
    assert p.out["status"] == "paused"
    p.event("switch_idea", idea_id="I1", reason="revisit the original implementation")
    assert p.out["workspace"] == workspace
    assert p.out["stage"] == "investigate" and not p.out["checks"]
    assert "score = 0" in (i1 / "src/eval.py").read_text()
    assert (tmp_path / job["manifest"]["path"]).is_file()
    assert [row["idea_id"] for row in p.out["idea_runs"]] == ["I1", "I2"]


def test_workspace_denied_or_conflicting(tmp_path):
    p = project_at_implementation(tmp_path, authorize=False)
    with pytest.raises(ValueError, match="worktree outside scope"):
        p.call("workspace")
    p.event("change", kind="resources", scope=dict(SCOPE, worktree=True), reason="allow isolation")
    p.plan()
    key = idea_key(load(tmp_path))
    collision = tmp_path / ".researchbox/worktrees" / key
    collision.mkdir(parents=True)
    with pytest.raises(ValueError, match="already exists"):
        p.call("workspace")
    assert collision.is_dir()


def test_candidate_trial_does_not_consume_more_than_shared_cap(tmp_path):
    p = project_at_implementation(tmp_path, fallback=2)
    i1 = tmp_path / p.call("workspace")["workspace"]["path"]
    record_sources(p, i1 / "src/eval.py", score=0)
    p.trial(verdict="reject")
    p.research("I2")
    p.plan()
    i2 = tmp_path / p.call("workspace")["workspace"]["path"]
    record_sources(p, i2 / "src/eval.py", score=3)
    p.event("batch", **dict(p.spec(1), id="B2"))
    assert p.out["status"] == "paused" and "候补共享额度不足" in p.out["reason"]
    assert len(load(tmp_path)["batches"]) == 1


def test_interrupted_creation_is_reused_and_unknown_run_blocks_switch(tmp_path, monkeypatch):
    p = project_at_implementation(tmp_path)
    allocate = workspaces.allocate

    def interrupt(root, entry):
        allocate(root, entry)
        raise OSError("interrupted after Git wrote the worktree")

    with monkeypatch.context() as patch:
        patch.setattr(workspaces, "allocate", interrupt)
        with pytest.raises(OSError, match="interrupted"):
            p.call("workspace")
    registered = p.call("status")["workspace"]
    assert not registered["ready"]
    workspace = p.call("workspace")["workspace"]
    assert workspace == dict(registered, ready=True)
    record_sources(p, tmp_path / workspace["path"] / "src/eval.py", score=0)
    p.event("batch", **p.spec(1))
    with locked(tmp_path) as state:
        state["stage"] = "running"
        batch = state["batches"][-1]
        batch["status"] = "running"
        batch["jobs"][0].update(status="started", runtime="unknown")
    with pytest.raises(ValueError, match="reconcile"):
        p.event("switch_idea", idea_id="I2", reason="launch status unknown")
    assert p.call("status")["selected_idea"] == "I1"
