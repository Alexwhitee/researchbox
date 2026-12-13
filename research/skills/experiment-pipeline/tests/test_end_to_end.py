import itertools
import json
from pathlib import Path
import subprocess
import sys

import pytest
from scenario import Project, SKILLS, load

GATES = ["G1", "G2", "G3", "G4"]


@pytest.mark.parametrize("mask", list(itertools.product((False, True), repeat=4)))
def test_A01_A02_all_decision_combinations(tmp_path, mask):
    gates = [g for g, enabled in zip(GATES, mask) if enabled]
    p = Project(tmp_path, human_gates=gates)
    p.full()
    p.analyze()
    p.answer("write")
    assert p.out["stage"] == "write"
    p.draft()
    assert p.prompts == gates
    s = load(p.root)
    assert s["stage"] == "done" and len(s["batches"]) == 2
    assert s["budget"]["reserved"]["wall_seconds"] == 0
    assert s["budget"]["consumed"]["wall_seconds"] > 0
    assert [d["gate"] for d in s["decisions"] if d["source"] == "human" and d["gate"] in GATES] == gates
    report = (tmp_path / "outputs/experiment-pipeline/handoff.md").read_text(encoding="utf-8")
    assert "Paired fixture score 4 vs fixed baseline 1" in report and "5 seeds" not in report


def test_A20_default_two_prompts(tmp_path):
    p = Project(tmp_path)
    p.full()
    p.analyze()
    assert p.prompts == ["G1", "G3"] and p.out["stage"] == "write"


def test_A16_A30_no_extra_compute_when_sufficient(tmp_path):
    p = Project(tmp_path, mode="auto", limits={"wall_seconds": 11})
    p.full()
    used = p.out["budget"]["consumed"]
    p.event("change", kind="budget", limits=used, reason="no more compute")
    assert p.out["budget"]["remaining"]["wall_seconds"] == 0
    p.analyze(supplement=True)
    p.draft()
    assert not p.prompts and p.out["stage"] == "done"
    assert len(load(tmp_path)["batches"]) == 2


def test_A17_auto_minimal_supplement_then_draft(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze(complete=False, supplement=True)
    assert p.out["stage"] == "dispatch"
    p.execute(3)
    p.analyze()
    p.draft()
    assert not p.prompts and len(load(tmp_path)["batches"]) == 3


def test_A27_clean_install(tmp_path):
    dest = tmp_path / "installed"
    repo = SKILLS.parents[1]
    command = [sys.executable, str(repo / "scripts/install.py"), "--skills-dir", str(dest),
               "--pack", "router", "--pack", "research", "--pack", "paper"]
    subprocess.run(command, cwd=tmp_path, check=True, capture_output=True)
    assert len(list(dest.glob("*/SKILL.md"))) == 32
    layout = subprocess.run(
        [sys.executable, "-I", str(dest / "experiment-pipeline/scripts/workflow.py"),
         "layout-init", "--project", str(tmp_path / "layout")],
        cwd=tmp_path, check=True, capture_output=True, text=True,
    )
    assert json.loads(layout.stdout)["ok"]
    assert (tmp_path / "layout/data/splits/dataset-notes.md").is_file()
    scenario = dest / "experiment-pipeline/tests/scenario.py"
    result = subprocess.run([sys.executable, "-I", str(scenario), str(tmp_path / "project")],
                            cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert Path(json.loads(result.stdout)["contracts"]) == dest.resolve() / "experiment-pipeline/scripts/contracts"
    cfg = dest / "experiment-pipeline/SKILL.md"
    cfg.write_text("local customization")
    subprocess.run(command, cwd=tmp_path, check=True, capture_output=True)
    assert cfg.read_text() == "local customization"
