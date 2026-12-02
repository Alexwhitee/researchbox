import csv
import json
from pathlib import Path
import subprocess
import sys


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/build_comparison_table.py"


def test_versions_sources_conflicts_and_mismatched_setups(tmp_path):
    start = {"paper_id": "preprint-id", "work_id": "work", "title": "Synthetic example", "version": "preprint",
             "read_scope": "full_text", "source": "https://example.org/preprint", "locator": "table 1",
             "task": "fit labels", "dataset_version": "sample-v1", "split": "test", "baseline": "reference",
             "metric": "accuracy", "unit": "fraction", "resources": "single worker", "result": "0.5"}
    published = {**start, "paper_id": "official-id", "version": "published", "locator": "table 2",
                 "source": "https://example.org/published"}
    original = tmp_path / "papers.jsonl"
    out = tmp_path / "comparison.csv"
    original.write_text("\n".join(json.dumps(row) for row in [
        start, published, {**published, "result": "0.8", "locator": "table 4"},
        {**published, "result": "0.9", "split": "validation", "noncomparable_reason": "validation results"},
        {**start, "work_id": "different-work", "paper_id": "third-id", "read_scope": "abstract",
         "locator": "", "dataset_version": ""},
    ]), encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(SCRIPT), "--input", str(original), "--output", str(out)], check=True)
    with out.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 4
    first, conflict, heldout, abstract = rows
    assert first["paper_ids"] == "preprint-id | official-id"
    assert "(published)" in first["citation"]
    assert first["source_locations"].count("table") == 2
    assert first["comparison"] == conflict["comparison"] == "unresolved_conflict"
    assert conflict["result"] == "0.8" and "table 4" in conflict["source_locations"]
    assert heldout["comparison"] == "not_comparable" and "validation results" in heldout["notes"]
    assert abstract["work_id"] == "different-work" and abstract["comparison"] == "not_comparable"
