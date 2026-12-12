import subprocess
import sys

import pytest

from scenario import CPU, Project, SKILLS, load, read, write
from workflow_state import locked

SCRIPT = SKILLS / "experiment-pipeline/scripts/workflow.py"


def test_A10_standalone_commands_are_guarded(tmp_path):
    p = Project(tmp_path)
    p.pool()
    marker = tmp_path / "attempt"
    code = "from pathlib import Path; Path('attempt').touch()"
    write(tmp_path / "card.json", dict(experiment_id="E0001", card_revision=1, approved=True))
    write(tmp_path / "queue.json", {"cwd": str(tmp_path), "phases": []})
    for script, args in [
        ("experiment-run/scripts/run_manifest.py", ["run", "--card", "card.json", "--", sys.executable, "-c", code]),
        ("experiment-run/scripts/run_training.py", ["--repo", ".", "--command", "python train.py", "--run-mode", "resume"]),
        ("experiment-queue/scripts/queue_manager.py", ["--manifest", "queue.json", "--state", "queue-state.json"]),
        ("paper-reproduction/scripts/orchestrate_repro.py", ["--repo", "."]),
        ("paper-reproduction/scripts/run_agent.py", ["--repo", ".", "--task", "task.json",
                                                     "--output", ".", "--model-profile", "model.json"]),
        ("paper-reproduction/scripts/repro_job.py", ["start", "--repo", ".", "--command-id", "C1",
                                                     "--plan-fingerprint", "any", "--timeout", "10"]),
        ("research-explore/scripts/orchestrate_explore.py", ["--repo", "."]),
        ("research-explore/scripts/campaign_runner.py", ["resume", "--output-dir", "."]),
    ]:
        result = subprocess.run([sys.executable, str(SKILLS / script), *args], text=True, cwd=tmp_path,
                                capture_output=True)
        assert result.returncode and "Managed project" in result.stderr, (script, result.stderr)
    assert not marker.exists() and not (tmp_path / "runs").exists()


def test_A11_two_concurrent_recoveries(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare("import time\ntime.sleep(.2)\n" + CPU)
    p.event("batch", **p.spec(1))
    cmd = [sys.executable, str(SCRIPT), "dispatch", "--project", str(tmp_path), "--batch", "B1"]
    procs = [subprocess.Popen(cmd, cwd=tmp_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(2)]
    results = [proc.communicate(timeout=20) for proc in procs]
    assert any(proc.returncode == 0 for proc in procs), results
    assert len(list(tmp_path.glob("runs/E*/*/run_manifest.json"))) == 1
    assert len(list(tmp_path.glob("runs/_runtime/*/spec.json"))) == 1
    p.call("resume")
    used = p.out["budget"]["consumed"]
    assert p.out["budget"]["reserved"]["wall_seconds"] == 0
    assert p.call("resume")["budget"]["consumed"] == used


def test_A19_import_old_project_without_authorization(tmp_path):
    (tmp_path / "PIPELINE.md").write_text("# Historical decision\napproved\n")
    import workflow
    assert "PIPELINE.md" in workflow.apply(tmp_path, "status")["found"]
    old = Project(tmp_path / "old", mode="auto")
    old.full()
    import shutil
    shutil.copytree(old.root / "runs", tmp_path / "runs")
    shutil.copy2(old.root / "PAPER_CONTRACT.md", tmp_path / "PAPER_CONTRACT.md")
    shutil.copy2(old.root / "test.json", tmp_path / "test.json")
    p = Project(tmp_path, import_contract="PAPER_CONTRACT.md",
                manifests=[old.out["batch"]["jobs"][0]["manifest"]["path"]])
    assert p.out["stage"] == "audit"
    assert not load(tmp_path)["batches"]
    write(tmp_path / "test.json", [999, 998])
    with pytest.raises(ValueError, match="changed input"):
        workflow.runs.formal_sources(tmp_path.resolve(), load(tmp_path))
    with pytest.raises((ValueError, IndexError)):
        p.execute(2)
    assert (tmp_path / "PIPELINE.md").read_text().startswith("# Historical decision")


def test_A25_A26_snapshot_and_tamper(tmp_path):
    p = Project(tmp_path)
    p.prepare()
    p.trial()
    b = load(tmp_path)["batches"][0]
    manifest = read(tmp_path / b["jobs"][0]["manifest"]["path"])
    assert manifest["schema_version"] == "1.1" and manifest["manifest_completeness"] == "COMPLETE"
    assert manifest["code_identity"]["commit"] is None
    p.event("batch", **p.spec(2))
    p.answer("approve")
    snap = tmp_path / b["snapshot"]["path"] / "src/eval.py"
    snap.chmod(0o644)
    snap.write_text("pass")
    with pytest.raises(ValueError, match="snapshot changed"):
        p.execute(2)
    assert not (tmp_path / "runs/E0002").exists()


@pytest.mark.parametrize("change", ["card", "command", "data", "source", "validation"])
def test_A28_approval_expires(tmp_path, change):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    p.event("batch", **p.spec(2))
    if change == "command":
        path = tmp_path / load(tmp_path)["batches"][-1]["jobs"][0]["card"]["path"]
        data = read(path)
        data["workflow"]["argv"].append("--change")
        write(path, data)
    elif change == "card":
        plan = read(tmp_path / "experiment_cards.json")
        plan["cards"][1]["seed_protocol"] = {"seeds": [0, 1]}
        write(tmp_path / "experiment_cards.json", plan)
    elif change == "source":
        (tmp_path / "src/eval.py").write_text("pass")
    elif change == "validation":
        write(tmp_path / "val.json", [11])
        with pytest.raises(ValueError, match="changed input"):
            p.call("resume")
    else:
        write(tmp_path / "test.json", [1, 2])
    with pytest.raises(ValueError):
        p.execute(2)
    assert not (tmp_path / "runs/E0002").exists()


def test_new_round_hides_old_conclusions(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.event("change", kind="code", reason="code changed")
    assert "batch" not in p.call("report")
    report = (tmp_path / "outputs/experiment-pipeline/handoff.md").read_text()
    assert "Tested paired difference" not in report and "claim-ledger" not in report and "B2" not in report
    assert len(load(tmp_path)["batches"]) == 2


def test_A31_revoke_grant(tmp_path):
    p = Project(tmp_path)
    p.prepare()
    p.event("batch", **p.spec(1))
    p.call("pause")
    with pytest.raises(ValueError):
        p.execute(1)
    p.call("resume")
    p.call("stop")
    for action in ("resume", "pause"):
        with pytest.raises(ValueError):
            p.call(action)
    with pytest.raises(ValueError):
        p.execute(1)
    assert not (tmp_path / "runs/E0001").exists()


def test_A32_project_and_revision_binding(tmp_path):
    first, second = [Project(tmp_path / k) for k in ("first", "second")]
    for project in (first, second):
        project.pool()
    reply = dict(id=first.out["pending_decision"]["id"], choice="I1", reason="author")
    with pytest.raises(ValueError):
        second.call("decide", **reply)
    revision = first.out["revision"]
    first.call("decide", **reply)
    state = first.call("decide", revision=revision, **reply)
    assert state["revision"] == revision + 1
    with pytest.raises(ValueError, match="stale"):
        first.call("pause", revision=revision)


@pytest.mark.parametrize("code", ["print('ready')", CPU + "\nraise SystemExit(3)", CPU.replace("score=score", "score=float('nan')")])
def test_A08_A33_failed_experiment_never_opens_G3(tmp_path, code):
    p = Project(tmp_path, mode="auto")
    p.prepare(code)
    p.trial()
    assert p.out["status"] == "finished" and p.out["batch"]["status"] == "failed"
    assert p.out["budget"]["consumed"]["wall_seconds"] > 0
    assert not (tmp_path / "runs/E0002").exists()


def test_A34_unacknowledged_launch(tmp_path):
    p = Project(tmp_path)
    p.prepare()
    p.event("batch", **p.spec(1))
    with locked(tmp_path.resolve()) as s:
        b = s["batches"][-1]
        s["stage"] = b["status"] = "running"
        b["jobs"][0]["status"] = "started"
        s["budget"]["reserved"] = b["cost"].copy()
    out = p.call("resume")
    assert "uncertain" in out["next"]
    p.execute(1)
    assert not (tmp_path / "runs/E0001").exists()
    assert p.out["budget"]["reserved"]["wall_seconds"] == 10


def test_A35_changed_result_blocks_writing_and_records_impact(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    path = tmp_path / p.out["batch"]["jobs"][0]["metrics"]["path"]
    write(path, dict(score=999))
    p.event("change", kind="result", reason="corrected score", claims=["C1"])
    assert p.out["stage"] == "audit" and p.out["impact"] == ["C1"]
    assert "paper.md:3" in " ".join(p.out["impact_locations"])
    assert not p.out.get("summary") and not p.out["writable"]
    with pytest.raises(ValueError, match="receipt"):
        p.analyze()


def test_strict_gpu_batch_on_simulated_host(tmp_path, monkeypatch):
    """Exercise real strict scheduler, workers and receipts, substituting screen and GPU discovery only."""
    import os
    import socket
    import shlex
    import queue_manager as qm
    from scenario import SCOPE

    p = Project(tmp_path, mode="auto", scope=dict(SCOPE, gpus=[0], host=socket.gethostname(), conda="base"),
                limits={"wall_seconds": 300, "gpu_seconds": 100})
    p.prepare()
    p.trial()
    plan = read(tmp_path / "experiment_cards.json")
    plan["cards"][1].update(seed_protocol={"seeds": [0, 1]}, budget={"gpu_hours": 0.1})
    write(tmp_path / "experiment_cards.json", plan)
    spec = p.spec(2)
    spec.update(gpu=True, jobs=[dict(spec["jobs"][0], seed=i, timeout_seconds=30) for i in (0, 1)])
    p.event("batch", **spec)
    starts = []

    def launch(job, gpu, conda_env, cwd, log_dir, conda_hook):
        starts.append(job["id"])
        result = subprocess.run(shlex.split(job["cmd"]), cwd=cwd, capture_output=True, text=True,
                                env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu)))
        assert result.returncode == 0, result.stderr
        qm.exit_receipt(job, log_dir).write_text(str(result.returncode))

    monkeypatch.setattr(qm, "free_gpus", lambda *args: [0])
    monkeypatch.setattr(qm, "screen_exists", lambda *args: False)
    monkeypatch.setattr(qm, "launch_strict_job", launch)
    monkeypatch.delenv("CONDA_PREFIX", raising=False)
    monkeypatch.setattr(qm.time, "sleep", lambda _: None)
    p.execute(2)
    p.execute(2)
    assert len(set(starts)) == len(starts) == 2
    assert p.out["batch"]["status"] == "success"
    assert p.out["budget"]["reserved"]["gpu_seconds"] == 0
    assert p.out["budget"]["consumed"]["gpu_seconds"] > 0
    queue = read(tmp_path / "runs/_batches/B2/queue_state.json")
    assert all(j["status"] == "completed" for j in queue["jobs"])
    with pytest.raises(ValueError, match="coverage"):
        p.analyze()


def test_repairs_bounded_and_charged(tmp_path):
    from scenario import SCOPE
    p = Project(tmp_path, mode="auto", scope=dict(SCOPE, repair=True))
    p.prepare("raise SystemExit(1)")
    fix = dict(cause="implementation", issue="bad input reader", action="patch", reason="wrong parser")
    for number in range(1, 4):
        p.event("batch", **dict(p.spec(1), id=f"R{number}"))
        p.call("dispatch", batch=f"R{number}")
        assert p.out["batch"]["status"] == "failed"
        with pytest.raises(ValueError, match="environment"):
            p.event("repair", **dict(fix, cause="environment"))
        if number < 3:
            p.event("repair", **fix)
            p.call("check", action="repair")
    with pytest.raises(ValueError, match="limit"):
        p.event("repair", **fix)
    with pytest.raises(ValueError, match="limit"):
        p.event("repair", **dict(fix, issue="same parser under another name"))
    with pytest.raises(ValueError, match="generated"):
        p.event("repair", **dict(fix, action="rebuild"))
    p.event("repair", **dict(fix, action="rebuild", generated_only=True))
    assert len(load(tmp_path)["batches"]) == 3
    assert p.out["budget"]["consumed"]["wall_seconds"] > 0
    assert not p.out["checks"] and p.out["stage"] == "trial"


def test_A14_changed_supplement_needs_review(tmp_path):
    p = Project(tmp_path, mode="manual")
    p.full()
    p.analyze(complete=False, supplement=True)
    p.answer("supplement", approve_batch=p.out["pending_decision"]["preview"]["approve_batch"])
    p.event("change", kind="batch", supplement=True, reason="add another setting")
    with pytest.raises(ValueError):
        p.execute(3)
    p.event("batch", **p.spec(4))
    assert p.out["pending_decision"]["gate"] == "G3"
    assert not (tmp_path / "runs/E0004").exists()


def test_unauthorized_runtime_retry(tmp_path):
    p = Project(tmp_path)
    p.prepare("raise SystemExit(3)")
    p.trial()
    job = p.out["batch"]["jobs"][0]
    runtime = tmp_path / "runs/_runtime"
    result = subprocess.run([sys.executable, str(SKILLS / "experiment-run/scripts/shared/runtime_runner.py"),
                             "--runtime-root", str(runtime), "retry", "--run-id", job["id"]],
                            cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode and "Managed project" in result.stdout
    assert len(list(runtime.iterdir())) == 1


@pytest.mark.parametrize("bad", ["missing", "broken", "future", "corrupt"])
def test_read_only_recovery_of_invalid_state(tmp_path, bad):
    p = Project(tmp_path, mode="auto")
    path = tmp_path / ".researchbox/workflow.json"
    if bad == "missing":
        path.unlink()
    elif bad == "broken":
        path.write_text("{")
    else:
        state = read(path)
        state["schema_version" if bad == "future" else "revision"] = 999
        write(path, state)
    old = path.read_bytes() if path.exists() else None
    out = p.call("status")
    assert out["status"] == "recovery_required" and "PIPELINE.md" in out["found"]
    with pytest.raises((ValueError, OSError)):
        p.call("dispatch", batch="B1")
    assert old == (path.read_bytes() if path.exists() else None)
    assert not (tmp_path / "runs").exists()


def test_training_cap_must_be_real_and_observed(tmp_path):
    p = Project(tmp_path)
    code = CPU.replace("sys.argv[1:]", "sys.argv[1:5]").replace("dict(score", "dict(completed_steps=8,score")
    p.prepare(code)
    plan = read(tmp_path / "experiment_cards.json")
    plan["cards"][0]["completion_contract"].update(max_steps=1, min_samples=2)
    write(tmp_path / "experiment_cards.json", plan)
    spec = p.spec(1)
    with pytest.raises(ValueError, match="max_steps"):
        p.event("batch", **spec)
    spec["jobs"][0]["argv"].extend(["--max-steps", "1"])
    p.event("batch", **spec)
    assert "steps" in p.execute(1)["reason"]
    assert p.out["batch"]["status"] == "failed"


def test_receipt_rechecks_original_input(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    from run_manifest import validate_manifest
    job = p.out["batch"]["jobs"][0]
    record = read(tmp_path / job["manifest"]["path"])
    write(tmp_path / "test.json", [1000])
    assert "input data missing or changed" in validate_manifest(record, check_files=True, base=tmp_path)


def test_A35_resume_rechecks_completed_draft(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    (tmp_path / "claim-ledger.csv").write_text("corrected ledger needs review")
    out = p.call("resume")
    assert out["stage"] == "audit" and not out["writable"]
    assert "paper.md:3" in " ".join(out["impact_locations"])
    assert out["previous_draft"]["path"] == "paper.md"
    p.analyze()
    assert p.out["stage"] == "write"


def test_contract_edit_is_read_only_until_resume_and_replans(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    before = load(tmp_path)
    path = tmp_path / "PAPER_CONTRACT.md"
    path.write_text(path.read_text().replace("increases score", "reduces error"))
    for cmd in ("status", "report"):
        out = p.call(cmd)
        assert (out["status"], out["stage"]) == ("recovery_required", "audit")
        assert not out["writable"] and "draft" not in out["artifacts"]
        assert load(tmp_path) == before
    first = p.call("resume")
    assert first == p.call("resume")
    assert first["budget"]["consumed"] == before["budget"]["consumed"]
    assert all("expired" in d for d in load(tmp_path)["decisions"] if d["gate"] == "G4")
    p.event("change", kind="protocol", reason="adopt revised contract")
    assert p.out["stage"] == "plan" and not p.out["writable"]
    assert p.out["previous_draft"] == before["artifacts"]["draft"]


def test_paused_invalid_evidence_never_resumes_on_query(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.call("pause")
    (tmp_path / "audit.md").unlink()
    for cmd in ("status", "report"):
        assert p.call(cmd)["status"] == "paused" and not p.out["writable"]
    assert p.call("resume")["stage"] == "audit"
