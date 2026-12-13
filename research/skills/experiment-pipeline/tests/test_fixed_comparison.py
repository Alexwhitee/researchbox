import pytest

from scenario import CPU, TRIAL, load, read, write
from test_idea_workspaces import project_at_implementation


def register(p, **options):
    write(p.root / "val.json", [2, 4])
    write(p.root / "test.json", [10, 20])
    write(p.root / "baseline.json", {"runs": [{"seed": 0, "n": 2, "score": 1}]})
    p.event("comparison", **dict(dict(
        data="val.json", baseline="baseline.json", evaluator_sources=["src/eval.py"],
        metric="score", direction="higher", unit="points per query", argv=p.spec(1)["jobs"][0]["argv"],
        reason="freeze the cross-idea evaluator"), **options))
    return p.out["comparison"]["version"]


def prepare_sources(p, score):
    workspace = p.root / p.call("workspace")["workspace"]["source_path"]
    (workspace / "src/eval.py").write_text("raise RuntimeError('idea-local evaluator must not be used')\n")
    (workspace / "src/candidate.py").write_text(f"SCORE = {score}\n")
    p.event("implementation")


def test_rank_ideas_on_same_frozen_evaluator_and_validation(tmp_path):
    p = project_at_implementation(tmp_path)
    evaluator = "from candidate import SCORE\n" + CPU.replace("sum(data) / len(data)", "SCORE")
    (tmp_path / "src/eval.py").write_text(evaluator)
    version = register(p)
    prepare_sources(p, 0)
    spec = dict(p.spec(1), comparison=True, sources=["src/eval.py", "src/candidate.py"])
    with pytest.raises(ValueError, match="frozen validation"):
        p.event("batch", **dict(spec, data="test.json"))
    wrong = dict(spec["jobs"][0], argv=spec["jobs"][0]["argv"] + ["altered"])
    with pytest.raises(ValueError, match="frozen command"):
        p.event("batch", **dict(spec, jobs=[wrong]))
    p.event("batch", **spec)
    (tmp_path / "src/eval.py").write_text(evaluator + "# changed\n")
    with pytest.raises(ValueError, match="working source changed"):
        p.call("dispatch", batch="B1")
    (tmp_path / "src/eval.py").write_text(evaluator)
    first = p.execute(1)
    assert p.out["comparison_rankings"][version] == []
    assert read(tmp_path / first["manifest"]["path"])["comparison"]["version"] == version
    p.event("trial", **dict(TRIAL, verdict="reject"))
    assert p.out["selected_idea"] == "I2" and p.out["comparison"]["version"] == version
    p.research("I2")
    p.plan()
    prepare_sources(p, 3)
    p.event("batch", **dict(spec, id="B2"))
    p.call("dispatch", batch="B2")
    p.event("trial", **TRIAL)
    ranked = p.out["comparison_rankings"][version]
    assert [(row["idea_id"], row["score"], row["delta"]) for row in ranked] == [("I2", 3, 2), ("I1", 0, -1)]
    formal = p.spec(2)
    p.event("batch", **dict(formal, id="formal", sources=spec["sources"]))
    p.answer("approve")
    p.call("dispatch", batch="formal")
    assert p.out["stage"] == "audit"
    assert p.out["comparison_rankings"][version] == ranked


def test_diagnostics_stay_unranked_and_replacement_has_separate_version(tmp_path):
    p = project_at_implementation(tmp_path)
    version = register(p)
    workspace = p.root / p.call("workspace")["workspace"]["source_path"]
    (workspace / "src/eval.py").write_text(CPU)
    p.event("implementation")
    p.trial()
    assert p.out["comparison_rankings"][version] == []
    p.event("change", kind="protocol", reason="revise the validation design")
    with pytest.raises(ValueError, match="replace=true"):
        register(p, data="test.json")
    new_version = register(p, data="test.json", replace=True)
    assert version != new_version
    assert set(p.out["comparison_rankings"]) == {version, new_version}


def test_result_must_report_registered_baseline_and_sample_count(tmp_path):
    p = project_at_implementation(tmp_path)
    (tmp_path / "src/eval.py").write_text(CPU.replace("baseline=1", "baseline=99"))
    version = register(p)
    p.call("workspace")
    p.event("implementation")
    p.event("batch", **dict(p.spec(1), comparison=True))
    p.execute(1)
    with pytest.raises(ValueError, match="frozen baseline score or sample count"):
        p.event("trial", **TRIAL)
    assert p.call("status")["comparison_rankings"][version] == []
    assert load(tmp_path)["stage"] == "verify"
