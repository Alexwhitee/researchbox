"""A search hit only counts when it is the cited paper; failures are never dropped or hidden."""
import json

from citecheck import cli
from citecheck.models import Paper, Reference
from citecheck.reporter import ReportGenerator
from citecheck.verifier import CitationVerifier, QueryResult


def _verifier(monkeypatch, hits):
    """hits: dict source-method-name -> callable(ref) result; missing ones return None."""
    v = CitationVerifier(skip_online=False)
    v.session = object()
    for _, attr in CitationVerifier._SOURCES:
        monkeypatch.setattr(v, attr, hits.get(attr, lambda ref: None))
    return v


def _hit(title, source="Crossref", **kw):
    return lambda ref: QueryResult(ref_index=ref.index, found=True, source=source, matched_title=title, **kw)


def test_unrelated_top_hit_is_not_a_verification(monkeypatch):
    ref = Reference(index=1, title="Quantum Gradient Boosting for Protein Folding in Orbit")
    v = _verifier(monkeypatch, {"_query_semantic_scholar": _hit("A Survey of Rice Cultivation Practices", "SemanticScholar")})
    q = v._query_all_sources(ref)
    assert q.status == "unverified" and q.found is False
    assert any("different paper" in w for w in q.warnings)


def test_matching_hit_is_verified(monkeypatch):
    ref = Reference(index=1, title="Attention Is All You Need")
    v = _verifier(monkeypatch, {"_query_crossref": _hit("Attention is all you need")})
    q = v._query_all_sources(ref)
    assert q.status == "verified" and q.found and q.similarity >= 0.9


def test_partial_title_match_needs_review(monkeypatch):
    ref = Reference(index=1, title="Neural machine translation by jointly learning to align and translate")
    v = _verifier(monkeypatch, {"_query_openalex": _hit("Neural machine translation systems evaluation report", "OpenAlex")})
    q = v._query_all_sources(ref)
    assert q.status == "needs_review"
    assert any("check manually" in w.lower() for w in q.warnings)


def test_doi_match_verifies_even_with_reworded_title(monkeypatch):
    ref = Reference(index=1, title="Deep residual learning for image recognition models", doi="10.1109/CVPR.2016.90")
    v = _verifier(monkeypatch, {"_query_crossref": _hit("Deep Residual Learning for Image Recognition", matched_doi="https://doi.org/10.1109/cvpr.2016.90")})
    assert v._query_all_sources(ref).status == "verified"


def test_all_sources_erroring_is_check_failed_not_unverified(monkeypatch):
    ref = Reference(index=1, title="Some Real Looking Title About Graphs")
    boom = lambda r: QueryResult(ref_index=r.index, source="X", message="timeout")
    v = _verifier(monkeypatch, {attr: boom for _, attr in CitationVerifier._SOURCES})
    q = v._query_all_sources(ref)
    assert q.status == "check_failed" and q.found is False
    assert "existence not checked" in q.message


def test_searched_without_match_is_unverified(monkeypatch):
    ref = Reference(index=1, title="A Completely Invented Paper Title About Nothing")
    v = _verifier(monkeypatch, {})
    q = v._query_all_sources(ref)
    assert q.status == "unverified"


def test_chinese_titles_are_comparable():
    sim = CitationVerifier._title_similarity("基于图神经网络的故障诊断方法研究", "基于图神经网络的故障诊断方法")
    assert sim > 0.6
    assert CitationVerifier._title_similarity("基于图神经网络的故障诊断方法研究", "水稻栽培技术综述") < 0.2


def test_reporter_marks_unverified_loudly():
    paper = Paper(title="T", references=[Reference(index=1, title="Invented")])
    unverified = QueryResult(ref_index=1, status="unverified", message="No matching paper found")
    failed = QueryResult(ref_index=2, status="check_failed", message="All sources failed")
    paper.references.append(Reference(index=2, title="Other"))
    report = ReportGenerator().generate(paper, paper.references, [unverified, failed], [], [])
    assert "UNVERIFIED" in report and "NOT CHECKED" in report
    assert "Online Verified | 0/2" in report


def test_cli_json_has_one_status_per_reference(tmp_path, monkeypatch):
    (tmp_path / "main.tex").write_text(
        r"\documentclass{article}\begin{document}\title{T}Text \cite{a}.\bibliography{r}\end{document}",
        encoding="utf-8")
    (tmp_path / "r.bib").write_text(
        "@article{a, title={Some Title}, author={Doe, J}, year={2020}, journal={J}}\n"
        "@article{b, title={Another Title}, author={Roe, R}, year={2021}, journal={J}}\n", encoding="utf-8")
    out = tmp_path / "rep.md"
    js = tmp_path / "rep.json"
    monkeypatch.setattr("sys.argv", ["citecheck", str(tmp_path), "--skip-verification", "--skip-semantic", "-o", str(out), "--json", str(js)])
    cli.main()
    data = json.loads(js.read_text(encoding="utf-8"))
    assert [r["status"] for r in data["references"]] == ["not_checked", "not_checked"]
    assert len(data["references"]) == 2


class _Resp:
    def __init__(self, status, payload=None):
        self.status_code = status
        self._payload = payload or {}
        self.text = ""

    def json(self):
        return self._payload


class _Session:
    def __init__(self, status):
        self.status = status

    def get(self, url, timeout=15):
        return _Resp(self.status)


def test_rate_limited_sources_give_check_failed_not_unverified():
    v = CitationVerifier(skip_online=False)
    v.session = _Session(429)
    q = v._query_all_sources(Reference(index=1, title="A Perfectly Real Title About Graph Learning"))
    assert q.status == "check_failed", (q.status, q.message)
    assert "HTTP 429" in q.message


def test_reference_without_title_is_not_searched_and_says_so():
    v = CitationVerifier(skip_online=False)
    v.session = _Session(200)
    q = v._query_all_sources(Reference(index=3, raw_text="[?, ?]"))
    assert q.status == "unverified" and "nothing was searched" in q.message
