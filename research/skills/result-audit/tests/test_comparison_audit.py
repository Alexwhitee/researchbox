"""Numeric recovery and failure behavior using real CPU run manifests."""

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[4]
SKILLS = ROOT / "research/skills"
RUN = SKILLS / "experiment-run/scripts/run_manifest.py"
AUDIT = SKILLS / "result-audit/scripts/audit_scan.py"
LEDGER = SKILLS / "result-to-claim/scripts/claim_ledger.py"
WRITING = ROOT / "contracts/ledger_map.py"
EVALUATOR = """
import csv, json, sys
from pathlib import Path

work = json.loads(Path(sys.argv[1]).read_text())
arm, out = sys.argv[2:]
values = work[arm]
if work["metric"] == "accuracy":
    values = [int(prediction == truth) for prediction, truth in zip(values, work["labels"])]
with open(out, "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["unit_id", "split", "value"])
    writer.writerows((unit, "test", value) for unit, value in zip(work["units"], values))
"""


def csv_file(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)


class ComparisonTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "src").mkdir()
        (self.root / "src/evaluate.py").write_text(EVALUATOR, encoding="utf-8")
        for args in (("init", "-q"), ("add", "src"), ("-c", "user.name=Example", "-c", "user.email=test@example.org",
                                                   "commit", "-qm", "deterministic evaluator")):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def call(self, script, *args, expect=0):
        process = subprocess.run([sys.executable, "-I", str(script), *map(str, args)], cwd=self.root,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30)
        self.assertEqual(process.returncode, expect, process.stdout)
        return process.stdout

    def put(self, path, value):
        (self.root / path).write_text(json.dumps(value), encoding="utf-8")

    def make_case(self, metric):
        folder = self.root / metric
        folder.mkdir()
        problem = {"metric": metric, "units": ["a", "b", "c", "d"]}
        if metric == "accuracy":
            problem.update(labels=[0, 1, 0, 1], baseline=[0, 1, 1, 0], candidate=[0, 1, 0, 1])
            controls = {"dataset_version": "synthetic-v1", "metric_definition": "label equality", "tuning_budget": "none"}
        else:
            problem.update(baseline=[10, 30, 20, 20], candidate=[5, 15, 10, 10])
            controls = {"workload": "trace-v1", "environment": "frozen trace", "warmup": 0,
                        "resource_limit": "one worker", "unit": "ms"}
        self.put(folder / "task.json", problem)
        units = folder / "units.csv"
        csv_file(units, ["unit_id"], [(unit,) for unit in problem["units"]])
        selection = folder / "selection.csv"
        csv_file(selection, ["unit_id"], [("selection-item",)])
        card = folder / "card.json"
        experiment = "E0001" if metric == "accuracy" else "E0002"
        self.put(card, {"experiment_id": experiment, "card_revision": 1, "approved": True,
                        "paper_evidence_eligible": True, "datasets": ["synthetic fixture"],
                        "seed_protocol": {"na_reason": "deterministic"}})
        spec = {"claim_id": "C1", "experiment_id": experiment, "purpose": "final", "metric": metric,
                "keys": ["unit_id"], "evaluation_split": "test", "evaluation_units": str(units),
                "selection_sets": [{"split": "validation", "units": str(selection)}],
                "frozen_at": "2020-01-01T00:00:00Z"}
        for arm in ("baseline", "candidate"):
            raw = folder / f"{arm}.csv"
            stdout = self.call(RUN, "run", "--card", card, "--code-dir", "src", "--artifact", units,
                               "--run-root", folder / "runs", "--metric-file", raw,
                               "--", sys.executable, "src/evaluate.py", folder / "task.json", arm, raw)
            manifest = next(Path(line.strip()) for line in stdout.splitlines()
                            if line.strip().endswith("run_manifest.json"))
            self.call(RUN, "validate", manifest, "--check-files")
            spec[arm] = {"manifest": str(manifest), "results": str(raw), "controls": controls.copy()}
        return folder, spec

    def audit(self, folder, spec, name="report", expected=0):
        path, output = folder / "comparison.json", folder / f"{name}.json"
        self.put(path, spec)
        report = json.loads(self.call(AUDIT, "compare", path, "--root", self.root, "--out", output, expect=expected))
        self.assertEqual(json.loads(output.read_text()), report)
        return report, output

    def ledger(self, output, key, value, verdict="yes"):
        ledger = self.root / "claim-ledger.csv"
        csv_file(ledger, ["claim_id", "claim", "n_datasets", "value", "evidence_pointer", "raw_output_read",
                          "eval_type", "integrity_status", "verdict", "confidence", "reason"],
                 [("C1", "Comparison under the declared setup", 1, value, f"{output.relative_to(self.root)}#{key}", "Y",
                   "real_gt", "pass" if verdict == "yes" else "fail", verdict,
                   "medium" if verdict == "yes" else "low", "" if verdict == "yes" else "comparison failed")])
        return ledger

    def check_writing(self, ledger, expected=0):
        sentences, links = self.root / "sentences.csv", self.root / "links.csv"
        csv_file(sentences, ["claim_id", "verdict", "high_impact", "text"],
                 [("C001", "supported", "Y", "The method improves the metric under this setup.")])
        csv_file(links, ["ms_claim_id", "claim_ref"], [("C001", "C1")])
        return self.call(WRITING, "check-links", sentences, links, ledger, expect=expected)

    def test_numeric_recovery_and_writing_handoff(self):
        for mode, key, expected in (("accuracy", "delta_percentage_points", 50), ("median", "candidate_over_baseline", 0.5)):
            with self.subTest(metric=mode):
                folder, spec = self.make_case(mode)
                report, output = self.audit(folder, spec)
                self.assertEqual(report["paired_units"], 4)
                self.assertEqual(report["metrics"][key], expected)
                if mode == "accuracy":
                    self.assertEqual((report["metrics"]["baseline_accuracy"], report["metrics"]["candidate_accuracy"]), (0.5, 1))
                else:
                    self.assertEqual((report["metrics"]["baseline_median"], report["metrics"]["candidate_median"]), (20, 10))
                self.assertTrue(report["eligible_for_formal"])
                ledger = self.ledger(output, key, expected)
                self.call(LEDGER, "validate", ledger, "--root", self.root, "--strict")
                self.assertIn("check-links: ok", self.check_writing(ledger))

    def test_bad_inputs_and_stale_handoffs(self):
        folder, spec = self.make_case("accuracy")
        _, good = self.audit(folder, spec)
        base, candidate = spec["baseline"], spec["candidate"]
        raw, manifest_path = Path(candidate["results"]), Path(candidate["manifest"])
        original_raw, original_manifest = raw.read_bytes(), manifest_path.read_bytes()

        wrong = self.ledger(good, "delta_percentage_points", 1)
        self.assertIn("selected comparison metric", self.call(LEDGER, "validate", wrong, "--root", self.root, expect=1))
        raw.write_bytes(original_raw + b"\n")
        right = self.ledger(good, "delta_percentage_points", 50)
        self.assertIn("comparison source changed", self.call(LEDGER, "validate", right, "--root", self.root, expect=1))
        stale, _ = self.audit(folder, spec, "stale", 1)
        self.assertTrue(any("differs from the run manifest" in f["detail"] for f in stale["findings"]))
        raw.write_bytes(original_raw)

        for label, replacement, clue in (("pair", ("d", "not-d"), "unexpected"),
                                          ("duplicate", ("d", "a"), "duplicate evaluation key")):
            with self.subTest(failure=label):
                old, new = replacement
                raw.write_text(original_raw.decode().replace(f"{old},test", f"{new},test"), encoding="utf-8")
                manifest = json.loads(original_manifest)
                metric = next(item for item in manifest["artifacts"] if item["kind"] == "metrics")
                metric["sha256"] = hashlib.sha256(raw.read_bytes()).hexdigest()
                self.put(manifest_path, manifest)
                report, _ = self.audit(folder, spec, label, 1)
                self.assertTrue(any(clue in f["detail"] for f in report["findings"]))
        raw.write_bytes(original_raw)

        manifest = json.loads(original_manifest)
        manifest["exit_code"] = 1
        self.put(manifest_path, manifest)
        failed, _ = self.audit(folder, spec, "failed-run", 1)
        self.assertIn("run failed", failed["findings"][0]["detail"])
        manifest_path.write_bytes(original_manifest)

        cases = (("selection", {**spec, "selection_sets": [{"split": "validation", "units": spec["evaluation_units"]}]},
                  "selection includes evaluation units", "FAIL"),
                 ("missing", {k: v for k, v in spec.items() if k != "selection_sets"}, "no declared", "WARN"),
                 ("controls", {**spec, "baseline": {**base, "controls": {**base["controls"], "tuning_budget": "10"}}},
                  "different controls", "FAIL"),
                 ("expired", {**spec, "frozen_at": "2099-01-01T00:00:00Z"}, "predates", "FAIL"))
        for label, altered, clue, severity in cases:
            with self.subTest(failure=label):
                report, path = self.audit(folder, altered, label, 1)
                self.assertEqual(report["status"], severity)
                self.assertFalse(report["eligible_for_formal"])
                self.assertTrue(any(clue in f["detail"] for f in report["findings"]))
                ledger = self.ledger(path, "delta_percentage_points", 50)
                self.assertIn("ineligible", self.call(LEDGER, "validate", ledger, "--root", self.root, expect=1))
        _, exploratory = self.audit(folder, {**spec, "purpose": "exploratory"}, "explore")
        ledger = self.ledger(exploratory, "delta_percentage_points", 50)
        self.assertIn("ineligible", self.call(LEDGER, "validate", ledger, "--root", self.root, expect=1))
        ledger = self.ledger(good, "delta_percentage_points", 50, verdict="no")
        self.call(LEDGER, "validate", ledger, "--root", self.root)
        self.assertIn("exceeds the ceiling", self.check_writing(ledger, 1))


if __name__ == "__main__":
    unittest.main()
