from pathlib import Path
import pytest
from scenario import workflow, Project, load, write
import workflow_paper as paper
from workflow_state import artifact, locked

TEXT = r"""\begin{abstract}A small reproducible study.\end{abstract}
\cite{test}
\input{tables/results.tex}
\input{figures/results.tex}
\bibliography{references}
""" + "".join(r"\section{" + heading + "} Analysis of paired results.\n" for heading in paper.SECTIONS)
VERDICT = dict(assessment="Checked the comparison", anchor="Analysis of paired results.",
               route="pass", concerns=[], items=[])


def test_target_and_missing_section(tmp_path):
    state = workflow.apply(tmp_path, "start", dict(goal="test", billing="fixed", prepare_only=True))
    assert state["target"] == "review_ready" and not state["target_met"]
    assert len(paper.structure(TEXT)) == 7
    with pytest.raises(ValueError, match="section"):
        paper.structure(TEXT.replace("limitation", "other"))


def test_citation_must_match_pinned_source(tmp_path):
    text = "Evidence from an actual study. 10.1234/example"
    (tmp_path/"study.txt").write_text(text)
    source = artifact(tmp_path, "study.txt")
    s = dict(mandate=dict(materials={"study.txt":source}, publication="demo"))
    data = dict(venue_source="study.txt", citations=dict(test=dict(doi="10.1234/example",
                quote=text, source="study.txt")))
    bib = "@article{test, doi = {10.1234/example}}"
    assert paper.sources(tmp_path,s,data,TEXT,bib)
    with pytest.raises(ValueError, match="DOI"):
        paper.sources(tmp_path,s,data,TEXT,bib.replace("example", "fake"))


def fixture(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    (tmp_path/"main.tex").write_text(TEXT)
    (tmp_path/"main.pdf").write_bytes(b"%PDF-test")
    with locked(tmp_path) as s:
        tex = artifact(tmp_path, "main.tex")
        s["artifacts"]["draft"] = tex
        s.update(stage="review", target="review_ready", driver=dict(calls=5), mandate=dict(revisions=3),
                 quality=dict(inputs=[tex], version=tex["sha256"], pdf=artifact(tmp_path, "main.pdf"), reviews=[]))
    return p


def test_four_reviews_and_stale_pdf(tmp_path, monkeypatch):
    p = fixture(tmp_path)
    monkeypatch.setattr(paper.matrix, "coverage", lambda s: dict(complete=True))
    for _ in range(4):
        with locked(tmp_path) as s:
            paper.review(workflow, tmp_path, s, VERDICT)
    assert p.call()["target_met"] and p.out["quality_status"] == "passed"
    (tmp_path/"main.pdf").write_bytes(b"edited")
    assert not p.call()["target_met"] and p.out["status"] == "recovery_required"


def test_major_issue_requires_revision_and_recheck(tmp_path):
    p = fixture(tmp_path)
    issue = dict(id="R1-M1", severity="major", blocking=True, axis="experimental-design",
                 concern="Missing controls", claim_pointer="C1", resolution_test="show matched controls",
                 evidence_pointer="methods", evidence_status="located", status="open")
    with locked(tmp_path) as s:
        with pytest.raises(ValueError, match="unresolved"):
            paper.review(workflow, tmp_path, s, dict(VERDICT, concerns=[issue]))
        paper.review(workflow, tmp_path, s, dict(VERDICT, concerns=[issue], route="write"))
        for _ in range(3):
            paper.review(workflow, tmp_path, s, VERDICT)
    assert p.call()["stage"] == "write" and p.out["unresolved"]["0"] == [issue]
    assert not p.out["target_met"]
