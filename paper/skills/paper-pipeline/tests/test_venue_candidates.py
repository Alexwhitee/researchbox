import json
from pathlib import Path
import subprocess
import sys


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/venue_candidates.py"


def run(tmp_path, data, returncode=0):
    evidence = tmp_path / "venue-evidence.json"
    evidence.write_text(json.dumps(data), encoding="utf-8")
    result = subprocess.run([sys.executable, "-I", str(SCRIPT), "--input", str(evidence)],
                            capture_output=True, text=True)
    assert result.returncode == returncode, result.stderr
    return result if returncode else json.loads(result.stdout)


def test_frozen_venue_evidence(tmp_path):
    verified = {"status": "verified", "url": "https://example.org", "date": "2020-08-01"}
    unknown = {"status": "unverified", "reason": "source could not be retrieved"}
    no_match = {"status": "no_match", "reason": "search completed with no relevant paper"}
    conference = {"kind": "conference", "name": "Synthetic Systems", "identity": "synthetic-systems",
                  "edition": "2020", "track": "main", "fit": "match", "reason": "systems evaluation fits",
                  "official": {**verified, "summary": "systems evaluation"},
                  "precedents": {**verified, "papers": [{"title": "System evaluation", "url": "https://example.org/paper"}]}}
    profile = {"topic": "system evaluation", "contribution": "reliable timing"}
    journal = {**conference, "kind": "journal", "identity": "synthetic-journal", "name": "Synthetic Journal",
               "article_type": "Research Article", "journal_metadata": {**verified, "fees": "Synthetic fee record"}}
    report = run(tmp_path, {"profile": profile, "search": verified, "venues": [
        journal, conference, {**conference, "edition": "2019", "historical": True},
        {**conference, "track": "companion", "official": unknown, "fit": "uncertain"},
        {**journal, "identity": "broad-journal", "fit": "mismatch", "reason": "official scope excludes systems"},
        {**conference, "edition": "2018", "official": unknown, "precedents": no_match, "fit": "uncertain"},
        {**conference, "edition": "2017"}, {**conference, "edition": "2016"},
        {**conference, "edition": "2015"}, {**conference, "edition": "2014"},
    ]})
    assert len(report["candidates"]) == 5
    assert [row["edition"] for row in report["candidates"][:-1]] == ["2020", "2017", "2016", "2015"]
    assert report["candidates"][-1]["kind"] == "journal"
    assert report["reviewed"][2]["status"] == "historical"
    assert report["reviewed"][3]["status"] == "provisional"
    assert report["reviewed"][3]["pending"] == ["official_scope"]
    assert report["reviewed"][4]["status"] == "excluded"
    assert report["reviewed"][5]["status"] == "unresolved"
    assert report["reviewed"][5]["precedents"]["status"] == "no_match"

    for search in (no_match, unknown):
        empty = run(tmp_path, {"profile": profile, "search": search, "venues": []})
        assert empty["search"]["status"] == search["status"] and empty["candidates"] == []
    bad_scope = run(tmp_path, {"profile": profile, "search": verified, "venues": [
        {**conference, "official": unknown},
    ]}, returncode=2)
    assert "official scope needed" in bad_scope.stderr
    duplicate = run(tmp_path, {"profile": profile, "search": verified, "venues": [
        conference, {**conference, "identity": "SYNTHETIC-SYSTEMS"},
    ]}, returncode=2)
    assert "duplicate venue edition or track" in duplicate.stderr
