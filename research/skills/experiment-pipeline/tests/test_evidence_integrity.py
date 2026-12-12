"""Composition regressions from the b6bf568 review. Use the real local workflow."""
import builtins

import pytest

from scenario import CHECKS, CPU, PROTOCOL, Project, load, read, write
import workflow_runs


def test_numbers_bound_to_roles_and_units(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    for sentence in ["R increases score by 999 points.", "R increases score by 4 points.",
                     "R increases score by 3%.", "R increases score from 4 to 1.",
                     "R increases score by 3 points and reaches 999."]:
        with pytest.raises(ValueError, match="numeric"):
            p.draft(sentence)
    p.draft("In 2025, R increases score from 1 to 4 by 3 points [12].")
    assert p.out["stage"] == "done"


def test_estimate_is_an_observation_not_proof_of_improvement(tmp_path, monkeypatch):
    monkeypatch.setitem(PROTOCOL, "formal", {"C1": dict(test="estimate", metric="score")})
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    write(tmp_path / "test.json", [0, 0])
    p.event("batch", **p.spec(2))
    p.execute(2)
    p.analyze()
    assert not p.out["writable"] and p.out["stage"] == "done"
    assert "score = 0" in (tmp_path / "outputs/experiment-pipeline/handoff.md").read_text()
    with pytest.raises(ValueError):
        p.call("check", action="write")


@pytest.mark.parametrize("negative", [2, 3])
def test_cannot_hide_conflicting_batch(tmp_path, negative):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    write(tmp_path / ("test.json" if negative == 2 else "extra.json"), [0, 0])
    p.event("batch", **p.spec(2))
    first = p.execute(2)
    p.analyze(complete=False, supplement=True)
    second = p.execute(3)
    good = (second if negative == 2 else first)["metrics"]["path"]
    p.analyze(evidence_pointer=good + "#score", value=read(tmp_path / good)["score"])
    assert p.out["stage"] == "done" and not p.out["writable"]
    assert f"E000{negative}" in " ".join(p.out["limitations"])
    p.event("change", kind="result", reason="scope the conclusion")
    p.analyze(evidence_pointer=good + "#score", value=read(tmp_path / good)["score"],
              verdict="partial", revision="Only in setting A")
    assert not p.out["writable"]
    p.event("change", kind="result", reason="document exclusion")
    p.event("analysis", ledger="claim-ledger.csv", audit="audit.md", summary="conflicting results",
            checks={"C1": dict(CHECKS, coverage_limit="Different evaluation populations, setting A only")})
    assert p.out["writable"]["C1"]["restricted"]
    row, = p.out["evidence_scope"]["claims"]
    assert row["coverage"]["conflicting_cards"] == [f"E000{negative}"]
    assert len(row["coverage"]["experiments"]) == 2
    assert row["status"] == "restricted" and row["wording"] == "Only in setting A"
    p.draft("Only in setting A", "partial")
    assert f"E000{negative}" in (tmp_path / "outputs/experiment-pipeline/handoff.md").read_text()


@pytest.mark.parametrize("file", ["PAPER_CONTRACT.md", "claim-ledger.csv", "audit.md"])
def test_recovery_agrees_without_reusing_unreadable_inputs(tmp_path, file):
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    orig = (tmp_path / file).read_bytes()
    (tmp_path / file).unlink()
    for cmd in ["status", "report"]:
        out = p.call(cmd)
        assert out["status"] == "recovery_required" and not out["writable"]
        assert "draft" not in out["artifacts"]
        assert load(tmp_path)["stage"] == "done"
    out = p.call("resume")
    assert out["stage"] == "audit" and not out["writable"]
    assert out["previous_draft"]["path"] == "paper.md"
    assert not load(tmp_path)["grant"]
    (tmp_path / file).write_bytes(orig)
    assert p.call("resume")["stage"] == "audit"
    p.analyze()
    assert p.out["stage"] == "write"


def test_reformatted_selection_copy_rejected(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    (tmp_path / "test.json").write_text("[2,4]")
    with pytest.raises(ValueError, match="independent"):
        p.event("batch", **p.spec(2))
    assert not (tmp_path / "runs/E0002").exists()


def test_disjoint_samples_can_have_identical_scores(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare(CPU.replace("sum(data)", "sum(row['value'] for row in data)"))
    for name, ids in [("val.json", "ab"), ("test.json", "cd")]:
        write(tmp_path / name, [dict(unit_id=k, value=v) for k, v in zip(ids, (2, 4))])
    p.trial()
    p.event("batch", **p.spec(2))
    p.execute(2)
    p.analyze()
    assert p.out["writable"]["C1"]["effect"]["candidate"] == 3
    assert load(tmp_path)["batches"][-1]["checked_units"]
    assert p.out["evidence_scope"]["claims"][0]["independence"]["method"] == "unit_id"


def test_paired_manifest_cannot_change_between_arms(tmp_path, monkeypatch):
    import comparison_audit
    from test_audit_regressions import paired_project
    manifest = tmp_path / paired_project(tmp_path).execute(2)["manifest"]["path"]
    original = comparison_audit.read_table

    def read_then_change(path, *args):
        result = original(path, *args)
        if path.name == "baseline.csv":
            manifest.write_text(manifest.read_text() + "\n")
        return result

    monkeypatch.setattr(comparison_audit, "read_table", read_then_change)
    report = comparison_audit.compare(manifest, tmp_path)
    assert report["status"] == "FAIL" and not report["eligible_for_formal"]
    assert any("changed during comparison" in f["detail"] for f in report["findings"])


@pytest.mark.parametrize("count", [1, 4, 16])
def test_single_verification_reads_data_once_and_rechecks_on_next_call(tmp_path, monkeypatch, count):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    plan = read(tmp_path / "experiment_cards.json")
    plan["cards"][1]["seed_protocol"] = {"seeds": list(range(count))}
    write(tmp_path / "experiment_cards.json", plan)
    p.trial()
    batch = p.spec(2)
    batch["jobs"] = [dict(batch["jobs"][0], seed=i) for i in range(count)]
    p.event("batch", **batch)
    p.execute(2)
    target = p.root / "test.json"
    opened = []
    real = builtins.open

    def watch(path, *args, **kwargs):
        if path == target:
            opened.append(path)
        return real(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", watch)
    state = load(p.root)
    workflow_runs.formal_sources(p.root, state)
    assert opened == [target]
    write(target, [9, 9])
    with pytest.raises(ValueError, match="changed input"):
        workflow_runs.formal_sources(p.root, state)


def test_replaced_file_inside_one_pass_is_rejected(tmp_path):
    from workflow_state import verification_hash
    path = tmp_path / "input"
    path.write_text("123")
    digest = verification_hash()
    original = digest(path)
    replacement = tmp_path / "new"
    replacement.write_text("456")
    replacement.replace(path)
    with pytest.raises(ValueError, match="during verification"):
        digest(path)
    assert verification_hash()(path) != original


def test_duplicate_evaluation_ids_and_changed_lists(tmp_path):
    from scenario import SCOPE, TRIAL
    scope = dict(SCOPE, data=SCOPE["data"] + ["selection.csv", "units.csv"])
    p = Project(tmp_path, mode="auto", scope=scope)
    p.prepare()
    (tmp_path / "selection.csv").write_text("unit_id\na\nb\n")
    p.event("batch", **p.spec(1), evaluation_units="selection.csv")
    p.execute(1)
    p.event("trial", **TRIAL)
    units = tmp_path / "units.csv"
    units.write_text("unit_id\nb\nc\n")
    with pytest.raises(ValueError, match="overlap"):
        p.event("batch", **p.spec(2), evaluation_units="units.csv")
    units.write_text("unit_id\nc\nd\n")
    p.event("batch", **p.spec(2), evaluation_units="units.csv")
    units.write_text("unit_id\nb\nc\n")
    with pytest.raises(ValueError, match="changed input"):
        p.execute(2)


def test_incompatible_pair_tool_blocks_before_grant(tmp_path, monkeypatch):
    import comparison_audit
    from test_audit_regressions import paired_project
    monkeypatch.delattr(comparison_audit, "MANAGED_PAIR_VERSION")
    with pytest.raises(ValueError, match="incompatible result-audit"):
        paired_project(tmp_path)
    assert not load(tmp_path)["grant"]
    assert not (tmp_path / "runs/E0002").exists()


def test_fractional_accuracy_units_and_rounding():
    from workflow_claims import check_quantities
    effect = dict(candidate=0.75, baseline=0.60, fraction=True, delta=0.15)
    check_quantities("Accuracy rises from 60% to 75% by 15 percentage points.", effect)
    check_quantities("Accuracy rises by 25%.", effect)
    check_quantities("Accuracy reaches 0.75 in Table 2.", effect)
    for claim in ["Accuracy rises by 15%.", "Accuracy increases by 25 percentage points.",
                  "Accuracy rises from 75% to 60%.", "Accuracy reaches 0.60."]:
        with pytest.raises(ValueError, match="numeric"):
            check_quantities(claim, effect)


def test_old_approval_cannot_skip_new_evidence_rules(tmp_path):
    from workflow_state import locked
    p = Project(tmp_path, mode="auto")
    p.full()
    p.analyze()
    p.draft()
    with locked(p.root) as state:
        state.pop("evidence_version")
    assert p.call()["status"] == "recovery_required"
    assert p.call("resume")["stage"] == "audit"
    assert not p.out["writable"]


def test_changed_after_last_access_rejected(tmp_path):
    from workflow_state import verification_hash
    path = tmp_path / "input"
    path.write_text("initial")
    verify = verification_hash()
    verify(path)
    path.write_text("x")
    with pytest.raises(ValueError, match="during verification"):
        verify.finish()


def test_old_manifest_validator_keeps_file_checks(tmp_path, monkeypatch):
    from workflow_state import verification_hash
    calls = []

    def old(result, check_files, base):
        calls.append((check_files, base))
        return ["original failure"]

    monkeypatch.setattr(workflow_runs.runner, "validate_manifest", old)
    assert workflow_runs.manifest_errors(tmp_path, {}, verification_hash()) == ["original failure"]
    assert calls == [(True, tmp_path)]
