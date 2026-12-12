"""Training verification must observe real progress within the declared limits."""
import json
from pathlib import Path
import shlex
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_training.py"
sys.path.insert(0, str(SCRIPT.parent))
import run_training as train


@pytest.mark.parametrize("log,flags,expected", [
    ("ready", {}, "insufficient_progress"),
    ("step=0 loss=0.2", {}, "insufficient_progress"),
    ("step=8 loss=0.2\nstep=1 loss=0.2", {}, "step_limit_exceeded"),
    ("step=1 loss=nan", {}, "insufficient_progress"),
    ("step=1 acc=0.5 loss=Inf", {}, "insufficient_progress"),
    ("step=1 loss=0.2", dict(returncode=1), "nonzero_exit"),
    ("step=1 loss=0.2", dict(cancelled=True), "cancelled"),
    ("step=1 loss=0.2", dict(timed_out=True), "monitoring_window_elapsed"),
    ("step=1 loss=0.2", {}, "short_run_verified"),
])
def test_short_run(log, flags, expected):
    execution = dict({"returncode": 0, "stdout": log}, **flags)
    result = train.decide_outcome(command="train.py", run_mode="short_run_verification", lane="trusted",
                                  timeout=10, execution=execution, progress=train.parse_progress(log), max_steps=1)
    assert result["stop_reason"] == expected
    assert (result["status"] == "success") == (expected == "short_run_verified")


def test_command_must_bind_limits_and_generate_fresh_metrics(tmp_path):
    script = tmp_path / "train.py"
    script.write_text("print('step=1 loss=0.2')\nopen('result.json','w').write('{\"loss\":0.2}')")
    cli = [sys.executable, str(SCRIPT), "--repo", str(tmp_path), "--no-gpu-monitor", "--command"]
    cmd = shlex.join([sys.executable, str(script)])
    opts = ["--run-mode", "short_run_verification", "--max-steps", "1", "--metric-file", "result.json"]
    def run(*args):
        return subprocess.run([*cli, *args], cwd=tmp_path, capture_output=True, text=True)
    assert run(cmd, *opts).returncode == 2
    assert run(cmd, "--run-mode", "resume", "--resume-from", "no-checkpoint").returncode == 2
    assert not (tmp_path / "result.json").exists()
    cmd += " --max-steps=1"
    result = run(cmd, *opts, "--require-metric", "accuracy")
    assert json.loads(result.stdout)["stop_reason"] == "invalid_metrics", result.stderr
    assert run(cmd, *opts).returncode == 2
    (tmp_path / "result.json").unlink()
    result = run(cmd, *opts, "--require-metric", "loss")
    assert json.loads(result.stdout)["stop_reason"] == "short_run_verified", result.stderr
