import json
import subprocess
import sys

import pytest
from scenario import CHECKS, Project, SKILLS, load, read
from workflow_policy import CONTRACTS
from workflow_state import gates
import validate_cards
import run_manifest


def test_A12_incorrect_metric_seed_and_preliminary(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    pilot = load(tmp_path)["batches"][0]["jobs"][0]["metrics"]["path"]
    for wrong in (dict(value="120"), dict(n_seeds="2"), dict(evidence_pointer=pilot + "#score", value="3")):
        with pytest.raises(ValueError):
            p.analyze(**wrong)
    assert p.call()["stage"] == "audit"


def test_A13_mixed_ledger_and_restricted_writing(tmp_path):
    fixture = SKILLS.parents[1] / "docs/walkthrough/fixtures"
    result = subprocess.run([sys.executable, str(CONTRACTS / "ledger_map.py"), "gate", "--json",
                             str(fixture / "PAPER_CONTRACT.md"), str(fixture / "claim-ledger.csv")],
                            capture_output=True, text=True)
    assert result.returncode == 1
    assert [r["status"] for r in json.loads(result.stdout)["claims"]] == ["open", "restricted", "blocked"]
    p = Project(tmp_path, mode="manual")
    p.full()
    p.analyze(verdict="partial", revision="Only in setting A")
    p.answer("write")
    with pytest.raises(ValueError):
        p.draft("R always wins", "partial")
    with pytest.raises(ValueError, match="unaudited"):
        p.draft("Only in setting A", "partial", "\n\nWe outperform every baseline by 99.9%.")
    p.draft("Only in setting A", "partial")
    assert p.out["stage"] == "done"


def test_A24_automatic_method_change_forbidden(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    # An amended audit can propose a materially new method. It cannot obtain a supplement grant.
    p.event("change", kind="result", reason="unresolved confounder")
    p.event("analysis", ledger="claim-ledger.csv", audit="audit.md", summary="need different model",
            checks={"C1": dict(CHECKS, minimum_met=False)},
            supplement=dict(p.spec(3), gap=dict(claim_id="C1", missing="fair model", changes_if="new run"),
                            same_method=False, new_information=True))
    assert p.out["stage"] == "done" and not p.prompts and len(load(tmp_path)["batches"]) == 2


def test_card_translation_is_stable():
    data = read(SKILLS / "experiment-plan/assets/example/cards.json")
    card = validate_cards.execution_card(data, "E0002")
    assert not run_manifest.check_card(card)
    assert card["paper_evidence_eligible"] and card["estimated_budget"] == card["budget"]
    data["cards"][1]["approval"]["approved_at"] = "later"
    assert card["card_revision"] == validate_cards.execution_card(data, "E0002")["card_revision"]


def test_explicit_overrides():
    assert gates({"mode": "auto", "human_gates": ["G3"]}) == ["G3"]
    assert gates({}, []) == []
    assert gates({}) == ["G1", "G3"]


def test_deadline_disallows_new_work(tmp_path):
    from scenario import SCOPE
    p = Project(tmp_path, mode="auto", scope=dict(SCOPE, deadline_epoch=1))
    p.prepare()
    p.event("batch", **p.spec(1))
    assert p.out["status"] == "finished" and not load(tmp_path)["batches"]
    assert not p.prompts and p.out["budget"]["consumed"]["wall_seconds"] == 0


def test_snapshot_credentials_and_external_paths(tmp_path):
    p = Project(tmp_path)
    p.prepare()
    (tmp_path / "src/.env").write_text("local")
    (tmp_path / "src/outside.py").symlink_to(tmp_path.parent / "other.py")
    for path in ("src/.env", "src/outside.py", "../other.py"):
        with pytest.raises(ValueError):
            p.event("batch", **dict(p.spec(1), sources=["src/eval.py", path]))
    assert not (tmp_path / "runs/E0001").exists()
