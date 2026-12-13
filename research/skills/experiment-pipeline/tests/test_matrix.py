import pytest
from scenario import Project, workflow, load, read, write
from workflow_state import locked
import workflow_matrix as matrix


def prepared(root):
    p = Project(root, mode="auto")
    p.prepare()
    with locked(root) as s:
        plan = read(root / s["plan"])
        batches = []
        for i, c in enumerate(plan["cards"], 1):
            c.update(requirement="required" if i < 4 else "optional", baselines=["fixed"])
            spec = p.spec(i)
            if i > 1:
                spec["kind"] = "full"
            batches.append(spec)
        write(root / s["plan"], plan)
        matrix.register(root, s, plan, dict(matrix=batches))
    return p


def test_matrix_auto_dispatch_and_audit(tmp_path):
    import workflow_supervisor as driver
    p = prepared(tmp_path)
    for i in (1, 2, 3):
        if i < 3:
            driver.step(workflow, tmp_path, load(tmp_path))
        assert p.call()["stage"] == "dispatch"
        driver.step(workflow, tmp_path, load(tmp_path))
        assert p.call()["coverage"]["remaining"] == 3-i
        if i == 1:
            from scenario import TRIAL
            p.event("trial", **TRIAL)
        elif i == 2:
            p.analyze()
    assert p.call()["coverage"]["complete"]
    assert p.out["coverage"]["rows"][-1]["status"] == "not_applicable"


def test_input_and_command_binding(tmp_path):
    p = prepared(tmp_path)
    spec = p.spec(1)
    spec["jobs"][0]["seed"] = 22
    with pytest.raises(ValueError, match="matrix"):
        p.event("batch", **spec)
    write(tmp_path / "val.json", [9])
    with pytest.raises(ValueError, match="changed input"):
        matrix.next_batch(tmp_path, load(tmp_path))


def test_holdout_across_rounds(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    s = load(tmp_path)
    s["round"] += 1
    with pytest.raises(ValueError, match="independent"):
        workflow.runs.prepare(tmp_path, s, dict(p.spec(2), id="Fresh"))


def test_training_checkpoint_integrity_and_progress(tmp_path):
    from workflow_state import sha
    from workflow_runs import paths
    source = dict(sha256="s")
    data = dict(sha256="d")
    job = dict(seed=42, version=2, argv=["train", "{checkpoint}"], card_id="E0001")
    failed = dict(job, id="attempt", status="failed")
    state = dict(mandate=True, batches=[dict(data=data, snapshot=source, jobs=[failed])])
    folder = tmp_path/paths(failed)/"products"
    folder.mkdir(parents=True)
    write(folder/"rng.json", [1, 2, 3])
    (folder/"model.bin").write_bytes(b"test")
    info = dict(data="d", source="s", seed=42, step=4, model=sha(folder/"model.bin"), rng=sha(folder/"rng.json"))
    write(folder/"checkpoint.json", info)
    matrix.checkpoint(tmp_path, state, job, "attempt", source, data, 8)
    assert job["resume_step"] == 4
    with pytest.raises(ValueError, match="incompatible"):
        matrix.checkpoint(tmp_path, state, dict(job, seed=7), "attempt", source, data, 8)
    write(folder/"rng.json", [3])
    with pytest.raises(ValueError, match="invalid checkpoint"):
        matrix.checkpoint(tmp_path, state, job, "attempt", source, data, 8)
