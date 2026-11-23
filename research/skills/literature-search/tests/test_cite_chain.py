"""Offline tests for the verification / audit chain (no network: Crossref is stubbed)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "cite"))

import verify_paper as vp  # noqa: E402
import audit_no_hallucination as aud  # noqa: E402
from utils import paper_id_hash  # noqa: E402


def _crossref(title, year, family):
    return {"message": {"title": [title], "issued": {"date-parts": [[year]]}, "author": [{"family": family, "given": "A"}]}}


def test_doi_verified_with_one_year_gap(monkeypatch):
    monkeypatch.setattr(vp, "rate_limited_request", lambda *a, **k: _crossref("Few-Shot Learning for Fault Diagnosis", 2023, "Wang"))
    r = vp.verify_by_doi("10.1/x", "Few-Shot Learning for Fault Diagnosis", 2022, ["Han Wang"])
    assert r["status"] == "VERIFIED" and r["details"]["year_diff"] == 1


def test_doi_rejected_when_year_gap_is_two(monkeypatch):
    monkeypatch.setattr(vp, "rate_limited_request", lambda *a, **k: _crossref("Few-Shot Learning for Fault Diagnosis", 2023, "Wang"))
    assert vp.verify_by_doi("10.1/x", "Few-Shot Learning for Fault Diagnosis", 2020, ["Han Wang"])["status"] == "MISMATCH"


def test_doi_rejected_when_title_belongs_to_another_paper(monkeypatch):
    monkeypatch.setattr(vp, "rate_limited_request", lambda *a, **k: _crossref("A Different Paper Entirely", 2023, "Wang"))
    assert vp.verify_by_doi("10.1/x", "Few-Shot Learning for Fault Diagnosis", 2023, ["Han Wang"])["status"] == "MISMATCH"


def test_doi_not_found(monkeypatch):
    monkeypatch.setattr(vp, "rate_limited_request", lambda *a, **k: None)
    assert vp.verify_by_doi("10.9999/fake", "Invented", 2023, ["Zed Nobody"])["status"] == "NOT_FOUND"


def test_batch_accepts_papers_envelope_and_logs(tmp_path, monkeypatch):
    monkeypatch.setattr(vp, "verify_paper", lambda p: {**p, "verification_status": "VERIFIED", "verification_details": {}})
    log = tmp_path / "v.jsonl"
    kept = vp.batch_verify([{"title": "T", "doi": "10.1/a", "year": 2022, "authors": ["A B"]}], log_path=str(log))
    assert len(kept) == 1
    rec = json.loads(log.read_text(encoding="utf-8").splitlines()[0])
    assert rec["event"] == "verification" and rec["verdict"] == "VERIFIED"


def _stub_live(monkeypatch, verdict):
    monkeypatch.setattr(aud, "verify_paper", lambda p: {**p, "verification_status": verdict})


def test_audit_fails_paper_missing_from_verification_log(monkeypatch):
    _stub_live(monkeypatch, "VERIFIED")  # even a live-real paper fails if it never went through the log
    paper = {"title": "Ghost paper", "doi": "10.1/ghost", "year": 2023, "authors": ["A B"]}
    report = aud.audit([paper], {})
    assert report["summary"]["failed"] == 1 and report["summary"]["missing_log_entries"] == 1
    assert report["per_paper"][0]["pass"] is False


def test_audit_passes_logged_and_live_verified_paper(monkeypatch):
    _stub_live(monkeypatch, "VERIFIED")
    paper = {"title": "Real paper", "doi": "10.1/real", "year": 2023, "authors": ["A B"]}
    log = {paper_id_hash(paper): {"event": "verification", "verdict": "VERIFIED"}}
    report = aud.audit([paper], log)
    assert report["summary"]["failed"] == 0 and report["per_paper"][0]["pass"] is True


def test_audit_fails_when_live_recheck_disagrees(monkeypatch):
    _stub_live(monkeypatch, "UNVERIFIED")
    paper = {"title": "Real paper", "doi": "10.1/real", "year": 2023, "authors": ["A B"]}
    log = {paper_id_hash(paper): {"event": "verification", "verdict": "VERIFIED"}}
    r = aud.audit([paper], log)["per_paper"][0]
    assert r["pass"] is False and r["drift"] is True
