import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


@pytest.mark.parametrize("key", ["result", "references"])
def test_import_keeps_source_and_requires_review(tmp_path, key):
    source = tmp_path / "deepxiv.json"
    source.write_text(json.dumps({key: [{
        "title": "A retrieval study",
        "arxiv_id": "2401.01234v2",
        "publish_at": "2024-01-04",
        "abstract": "An abstract from the source.",
        "tldr": "A derived sentence.",
        "label": "R3",
        "section_contents": {"Results": "An unchecked metric claim."},
    }]}), encoding="utf-8")
    output = tmp_path / "candidates.jsonl"
    cmd = [sys.executable, str(SCRIPTS / "import_deepxiv_evidence.py"), str(source), "--output", str(output)]
    subprocess.run(cmd, check=True, capture_output=True)
    row = json.loads(output.read_text())
    assert row["id"] == "arxiv:2401.01234v2"
    assert row["year"] == "2024"
    assert row["abstract"] == "An abstract from the source."
    assert row["evidence_depth"] == "metadata-only"
    assert row["do_not_cite"]
    assert row["provenance"]["record"] == 1
    assert row["provenance"]["section_names"] == ["Results"]
    assert subprocess.run(cmd, capture_output=True).returncode == 1

    cards = tmp_path / "cards.jsonl"
    subprocess.run([sys.executable, str(SCRIPTS / "build_evidence_cards.py"), "--input", str(output),
                    "--output", str(cards)], check=True, capture_output=True)
    card = json.loads(cards.read_text())
    assert card["do_not_cite"] and card["provenance"] == row["provenance"]


def test_invalid_record_fails_before_creating_output(tmp_path):
    source = tmp_path / "wrong.json"
    source.write_text('{"references":[{"title":"valid"},{}]}', encoding="utf-8")
    output = tmp_path / "candidates.jsonl"
    result = subprocess.run([sys.executable, str(SCRIPTS / "import_deepxiv_evidence.py"),
                             str(source), "--output", str(output)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "record 2" in result.stderr
    assert not output.exists()
