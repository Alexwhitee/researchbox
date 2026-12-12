"""Regression cases from the architecture audit, using isolated CPU jobs."""
import subprocess
import sys

import pytest

from scenario import CHECKS, CPU, PROTOCOL, SCOPE, SKILLS, Project, load, read, write


@pytest.mark.parametrize("kind", ["code", "protocol", "resources", "direction", "budget"])
def test_change_cannot_resume_or_launch(tmp_path, kind):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.event("batch", **p.spec(1))
    p.call("pause")
    updates = {"limits": {"wall_seconds": 2}} if kind == "budget" else {}
    p.event("change", kind=kind, reason="replan", **updates)
    assert p.out["status"] == "paused" and p.out["next"] == "paused"
    with pytest.raises(ValueError):
        p.event("batch", **dict(p.spec(1), id="New"))
    with pytest.raises(ValueError):
        p.execute(1)
    assert not list(tmp_path.rglob("run_manifest.json"))
    assert p.call("resume")["status"] == "active"
    assert not load(tmp_path)["grant"]


@pytest.mark.parametrize("values", [[0, 0], [1, 1]])
def test_formal_non_improvement_cannot_be_written_even_with_all_checks(tmp_path, values):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    write(tmp_path / "test.json", values)
    p.event("batch", **p.spec(2))
    p.execute(2)
    p.analyze()
    assert not p.out["writable"] and p.out["stage"] == "done"
    assert "C1" in " ".join(p.out["warnings"])
    p.event("change", kind="result", reason="record negative evidence")
    p.analyze(verdict="no", reason="no improvement")
    assert not p.out["writable"]


def test_wrong_key_and_strengthened_restriction(tmp_path):
    p = Project(tmp_path, mode="manual")
    p.full()
    p.analyze(verdict="partial", revision="Only in setting A")
    p.answer("write")
    item = p.out["writable"]["C1"]
    pointer = item["pointer"]
    for suffix in ("#baseline", "", ":2#score"):
        item["pointer"] = pointer.split("#")[0] + suffix
        with pytest.raises(ValueError, match="different result"):
            p.draft("Only in setting A", "partial")
    item["pointer"] = pointer
    with pytest.raises(ValueError, match="cited line"):
        p.draft("Only in setting A", "partial", ", and elsewhere")
    with pytest.raises(ValueError, match="restricted"):
        p.draft("Only in setting A, and the improvement extends to every setting", "partial")


@pytest.mark.parametrize("name", ["paper.md", "ms.csv", "links.csv", "visual.csv"])
def test_recheck_delivery_preserves_user_edits_and_evidence(tmp_path, name):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    (tmp_path / "visual.csv").write_text("claim_ref,artifact,location\nC1,plot.pdf,1\n")
    p.event("change", kind="result", reason="register figures too")
    p.analyze()
    p.event("draft", draft="paper.md", ms_ledger="ms.csv", links="links.csv", visual_links="visual.csv",
            integrity_checked=True, citations_checked=True, statistics_checked=True)
    assert p.call("resume")["stage"] == "done"
    path = tmp_path / name
    path.write_text("author edits")
    assert p.call()["status"] == "recovery_required"
    assert "draft" in load(tmp_path)["artifacts"]
    out = p.call("resume")
    assert out["stage"] == "write" and out["writable"] and "draft" not in out["artifacts"]
    assert out["previous_draft"]["path"] == "paper.md" and path.read_text() == "author edits"
    p.draft()
    assert "visual_links" not in p.call("resume")["artifacts"]


def test_changed_mapping_does_not_block_evidence_invalidation(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    (tmp_path / "links.csv").unlink()
    (tmp_path / "audit.md").write_text("correction")
    out = p.call("resume")
    assert out["stage"] == "audit" and not out["writable"] and out["impact_locations"]


def test_renamed_gap_cannot_repeat_work(tmp_path):
    p = Project(tmp_path, mode="auto", scope=dict(SCOPE, data=SCOPE["data"] + ["fresh.json"]))
    p.full()
    p.analyze(complete=False, supplement=True)
    p.execute(3)
    supplement = dict(p.spec(4), same_method=True, new_information=True,
                      gap=dict(claim_id="C1", missing="another setting", changes_if="survives shift"))
    p.event("analysis", ledger="claim-ledger.csv", audit="audit.md", summary="same data",
            checks={"C1": dict(CHECKS, minimum_met=False)}, supplement=supplement)
    assert p.out["stage"] == "done" and len(load(tmp_path)["batches"]) == 3
    p.call("resume")
    p.event("change", kind="result", reason="new data")
    write(tmp_path / "fresh.json", [8, 10])
    # The original description is still legitimate if fresh, authorized data are available.
    supplement["gap"]["missing"] = "other setting"
    p.event("analysis", ledger="claim-ledger.csv", audit="audit.md", summary="different data",
            checks={"C1": dict(CHECKS, minimum_met=False)}, supplement=dict(supplement, data="fresh.json"))
    assert p.out["stage"] == "dispatch"


PAIR_CODE = CPU + """
if split == "test":
    for arm, values in (("baseline", [0, 1]), ("candidate", [1, 1])):
        path = Path(out).with_name(arm + ".csv")
        path.write_text("unit_id,split,value\\na,test,%d\\nb,test,%d\\n" % tuple(values))
    Path(out).write_text(json.dumps(dict(score=1, baseline=0.5, n=len(data), split=split, seed=int(seed))))
"""


def paired_project(root, selection="x", code=PAIR_CODE):
    p = Project(root, mode="auto", scope=dict(SCOPE, data=SCOPE["data"] + ["units.csv", "selection.csv"]))
    p.prepare(code)
    p.trial()
    (root / "units.csv").write_text("unit_id\na\nb\n")
    (root / "selection.csv").write_text(f"unit_id\n{selection}\ny\n")
    batch = p.spec(2)
    batch["jobs"][0]["paired"] = dict(metric="accuracy", evaluation_units="units.csv",
        selection_sets=[dict(split="validation", units="selection.csv")],
        controls=dict(dataset_version="v1", metric_definition="match", tuning_budget=0))
    p.event("batch", **batch)
    return p


def test_managed_paired_to_draft_and_correction(tmp_path):
    p = paired_project(tmp_path)
    job = p.execute(2)
    manifest = job["manifest"]["path"]
    cmd = [sys.executable, str(SKILLS / "result-audit/scripts/audit_scan.py"), "compare",
           str(tmp_path / manifest), "--root", str(tmp_path), "--out", str(tmp_path / "pair.json")]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    report = read(tmp_path / "pair.json")
    assert report["eligible_for_formal"] and report["metrics"]["delta_percentage_points"] == 50
    with pytest.raises(ValueError, match="paired job"):
        p.analyze()
    citation = "pair.json#delta_percentage_points"
    write(tmp_path / "pair.json", dict(report, metrics=dict(report["metrics"], delta_percentage_points=100)))
    with pytest.raises(ValueError, match="comparison"):
        p.analyze(evidence_pointer=citation, value=100)
    write(tmp_path / "pair.json", report)
    p.analyze(evidence_pointer=citation, value=50)
    p.draft()
    assert p.call("resume")["stage"] == "done"
    (tmp_path / manifest).with_name("candidate.csv").write_text("changed")
    assert p.call("resume")["stage"] == "audit" and not p.out["writable"]


def test_changing_predeclared_units_blocks_dispatch(tmp_path):
    p = paired_project(tmp_path)
    (tmp_path / "units.csv").write_text("unit_id\na\nx\n")
    with pytest.raises(ValueError, match="changed"):
        p.execute(2)
    assert not (tmp_path / "runs/E0002").exists()


def test_paired_overlap_and_inconsistent_summary(tmp_path):
    from comparison_audit import compare
    with pytest.raises(ValueError, match="selection includes"):
        paired_project(tmp_path / "leak", selection="a")
    p = paired_project(tmp_path / "wrong", code=PAIR_CODE.replace("score=1,", "score=0.8,"))
    job = p.execute(2)
    report = compare(p.root / job["manifest"]["path"], p.root)
    assert not report["eligible_for_formal"] and report["status"] == "FAIL"
    assert "summary" in report["findings"][0]["detail"]


@pytest.mark.parametrize("score, passed", [(0.25, True), (1.25, False)])
def test_lower_is_better_uses_formal_baseline_not_pilot_threshold(tmp_path, monkeypatch, score, passed):
    monkeypatch.setitem(PROTOCOL, "direction", "lower")
    p = Project(tmp_path, mode="auto")
    p.prepare(statement="R decreases score")
    write(tmp_path / "val.json", [0, 0])
    p.trial()
    write(tmp_path / "test.json", [score, score])
    p.event("batch", **p.spec(2))
    p.execute(2)
    p.analyze(claim="R decreases score")
    assert bool(p.out["writable"]) is passed


@pytest.mark.parametrize("limit, passed", [(0.2, True), (0.1, False)])
def test_predeclared_upper_bound_on_gain(tmp_path, monkeypatch, limit, passed):
    # A separate, pre-specified precision claim. A failed improvement is not proof of equivalence.
    monkeypatch.setitem(PROTOCOL, "formal", {"C1": dict(metric="upper_gain", test="at_most", limit=limit)})
    p = Project(tmp_path, mode="auto")
    statement = "The upper gain bound is at most " + str(limit)
    p.prepare(CPU.replace("score=score,", "upper_gain=0.2, score=score,"),
              statement=statement, extra_metrics=["upper_gain"])
    p.trial()
    p.event("batch", **p.spec(2))
    path = p.execute(2)["metrics"]["path"]
    p.analyze(evidence_pointer=path + "#upper_gain", value=0.2, claim=statement, supports="upper gain 0.2")
    assert bool(p.out["writable"]) is passed
