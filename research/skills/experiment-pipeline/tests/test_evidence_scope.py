import pytest

from scenario import CHECKS, Project, load, read, write
from workflow_claims import check_quantities


def test_one_scope_across_draft_report_and_visual_impact(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    scope = p.call("check", action="write")["evidence_scope"]
    assert scope == p.call()["evidence_scope"] == p.call("report")["evidence_scope"]
    assert scope["scope"] == "managed" and scope["valid"] and scope["evidence_version"] == 3
    claim, = scope["claims"]
    assert claim["metric"] == p.out["writable"]["C1"]["effect"]
    assert claim["metric"]["unit"] == "points per query" and claim["metric"]["delta"] == 3
    assert claim["coverage"]["included_cards"] == ["E0002"]
    assert claim["independence"]["basis"] == CHECKS["independence_basis"]
    assert claim["sources"][0]["key"] == "score"
    export = tmp_path / "outputs/experiment-pipeline/evidence-scope.json"
    assert read(export) == scope
    write(export, {"claims": []})
    assert p.call("check", action="write")["evidence_scope"] == scope
    p.draft()
    (tmp_path / "visual.csv").write_text("claim_ref,artifact,location\nC1,fig.pdf,Figure 2\nC1,talk.pptx,Slide 8\n")
    p.event("change", kind="result", reason="register locations")
    p.analyze()
    p.event("draft", draft="paper.md", ms_ledger="ms.csv", links="links.csv", visual_links="visual.csv",
            integrity_checked=True, citations_checked=True, statistics_checked=True)
    (tmp_path / claim["sources"][0]["path"]).write_text("changed")
    before = load(tmp_path)
    invalid = p.call("report")["evidence_scope"]
    assert invalid == read(export) and not invalid["valid"] and not invalid["claims"]
    assert invalid["reasons"][0]["code"] == "changed_input"
    assert before == load(tmp_path)
    impact = " ".join(p.call("resume")["impact_locations"])
    assert all(location in impact for location in ["paper.md:3", "Figure 2", "Slide 8"])


@pytest.mark.parametrize("field", ["independence_basis", "independence_limitations"])
def test_boolean_alone_never_proves_independence(tmp_path, monkeypatch, field):
    monkeypatch.delitem(CHECKS, field)
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    row, = p.out["evidence_scope"]["claims"]
    assert not p.out["writable"] and row["status"] == "blocked"
    assert row["reasons"][0]["code"] == "independence_unverified"


def test_stale_audit_tools_prevent_writing(tmp_path, monkeypatch):
    import ledger_map
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    monkeypatch.delattr(ledger_map, "GATE_VERSION")
    with pytest.raises(ValueError, match="incompatible"):
        p.call("check", action="write")
    scope = p.call()["evidence_scope"]
    assert not scope["valid"] and scope["reasons"][0]["code"] == "incompatible"


def test_numeric_direction():
    effect = dict(candidate=8, baseline=10, delta=2, direction="lower", fraction=False)
    for text in ("误差降低 2", "Error decreased by 2", "Error dropped by 20%"):
        check_quantities(text, effect)
    for text in ("误差提高 2", "Error rose by 2", "Error increased by 20%"):
        with pytest.raises(ValueError, match="numeric"):
            check_quantities(text, effect)


@pytest.mark.parametrize("fields", [dict(confidence="low"), dict(integrity_status="fail"),
                                     dict(eval_type="synthetic_proxy"), dict(integrity_status="warn")])
def test_static_blocks_are_preserved_as_reasons(tmp_path, fields):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze(**fields)
    row, = p.out["evidence_scope"]["claims"]
    assert row["status"] == "blocked" and row["reasons"][0]["code"] == "static"
    assert not p.out["writable"]


def test_scope_preserves_incomplete_evidence_without_claim(tmp_path, monkeypatch):
    monkeypatch.setitem(CHECKS, "uncertainty", False)
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    row, = p.out["evidence_scope"]["claims"]
    assert row["status"] == "blocked" and row["reasons"][0]["code"] == "uncertainty"
    assert row["sources"] and not p.out["writable"]


def test_report_omits_unsupported_ledger_numbers(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze(supports="Improved by 999 points")
    assert "999 points" not in (tmp_path / "outputs/experiment-pipeline/handoff.md").read_text()
    assert not p.out["evidence_scope"]["claims"][0]["supports"]


def test_stale_pair_tool_after_analysis_invalidates_scope(tmp_path, monkeypatch):
    import comparison_audit
    from test_audit_regressions import paired_project
    p = paired_project(tmp_path)
    manifest = p.execute(2)["manifest"]["path"]
    write(tmp_path / "pair.json", comparison_audit.compare(tmp_path / manifest, tmp_path))
    p.analyze(evidence_pointer="pair.json#delta_percentage_points", value=50)
    assert p.out["evidence_scope"]["claims"][0]["metric"]["display_unit"] == "percentage points"
    monkeypatch.delattr(comparison_audit, "MANAGED_PAIR_VERSION")
    assert p.call("resume")["stage"] == "audit"
    assert not p.out["writable"] and not p.out["evidence_scope"]["valid"]


def test_thesis_guidance_and_unmanaged_projects(tmp_path):
    import workflow
    assert workflow.apply(tmp_path, "status")["status"] == "unmanaged"
    assert not (tmp_path / ".researchbox").exists()
    p = Project(tmp_path, mode="auto", paper="thesis")
    p.full()
    p.analyze()
    assert p.call("check", action="write")["evidence_scope"]["valid"]
    (tmp_path / "guidance.md").write_text("Review the evidence in Chapter 3.")
    p.event("draft", draft="guidance.md", integrity_checked=True, citations_checked=True, statistics_checked=True)
    assert p.out["status"] == "finished"
    (tmp_path / "audit.md").write_text("new findings")
    assert p.call("resume")["stage"] == "audit"
    assert p.out["previous_draft"]["path"] == "guidance.md"


def test_bad_number_in_revision_never_reaches_other_consumers(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze(verdict="partial", revision="R improves by 999 points in setting A")
    row, = p.out["evidence_scope"]["claims"]
    assert row["status"] == "blocked" and not row["wording"] and not p.out["writable"]
    assert row["reasons"][0]["code"] == "quantity"
