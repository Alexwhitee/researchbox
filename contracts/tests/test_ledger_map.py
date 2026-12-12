import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CONTRACTS = Path(__file__).resolve().parents[1]
ROOT = CONTRACTS.parent
SCRIPT = CONTRACTS / "ledger_map.py"


def find_one(pattern: str) -> Path:
    hits = sorted(ROOT.glob(pattern))
    if len(hits) != 1:
        raise RuntimeError(f"expected exactly one match for {pattern}, got {hits}")
    return hits[0]


CLAIM_LEDGER_PY = find_one("research/skills/result-to-claim/scripts/claim_ledger.py")
INTEGRITY_PY = find_one("paper/skills/integrity-audit/scripts/integrity_tools.py")


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


CL = load(CLAIM_LEDGER_PY, "claim_ledger_real")
IA = load(INTEGRITY_PY, "integrity_tools_real")


def run(*args):
    cp = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout, cp.stderr


def run_tool(path: Path, *args):
    cp = subprocess.run([sys.executable, "-I", str(path), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return cp.returncode, cp.stdout + cp.stderr


HEADER = "| id | statement | primary | minimum_convincing_evidence | anti_claim | where |\n|---|---|---|---|---|---|\n"


def contract_text(rows: list[str]) -> str:
    return "# contract\n\n## Claims\n\n" + HEADER + "\n".join(rows) + "\n\nTrailing text.\n"


GOOD_ROWS = [
    "| C1 | Method X beats Y on Z | true | 5 seeds, same budget | gain only from more parameters | Sec 4 |",
    "| C2 | X is cheaper than Y | false | wall-clock on same GPU | | Sec 5 |",
    "| C3 | X transfers to W | false | one more dataset | dataset leakage | Sec 5 |",
]


def claim_row(cid, verdict, root: Path, **kw):
    base = dict.fromkeys(CL.FIELDS, "")
    base.update(
        claim_id=cid, claim=f"claim {cid}", n_datasets="1", n_seeds="5", value="85.3",
        evidence_pointer="main.json#acc", raw_output_read="Y", eval_type="real_gt",
        integrity_status="pass", verdict=verdict, confidence="medium",
        supports="s", does_not_support="d", missing_evidence="m", revision="narrow it", next_step="experiment-plan: x",
    )
    if verdict == "no":
        base.update(reason="contradicted", confidence="low")
    base.update(kw)
    return base


def ms_row(mid, verdict, **kw):
    base = dict.fromkeys(IA.FIELDS, "")
    base.update(
        claim_id=mid, file="paper.tex", line="10", section="Results", kind="numeric",
        high_impact="Y", text="X reaches 85.3 accuracy on Z.", cite_keys="", read_scope="own-results",
        verdict=verdict, evidence_pointer="main.json#acc", evidence_quote="accuracy 85.3 on Z", notes="n",
    )
    base.update(kw)
    return base


def write_csv(path: Path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        (self.tmp / "main.json").write_text('{"acc": 85.3}', encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def contract(self, rows=None):
        p = self.tmp / "contract.md"
        p.write_text(contract_text(rows or GOOD_ROWS), encoding="utf-8")
        return p

    def ledger(self, rows):
        p = self.tmp / "ledger.csv"
        write_csv(p, CL.FIELDS, rows)
        return p

    def ms(self, rows):
        p = self.tmp / "ms.csv"
        write_csv(p, IA.FIELDS, rows)
        return p

    def links(self, pairs):
        p = self.tmp / "links.csv"
        write_csv(p, ["ms_claim_id", "claim_ref"], [{"ms_claim_id": a, "claim_ref": b} for a, b in pairs])
        return p


class SchemaGuard(Base):
    """The fixtures must be valid under the real validators, so schema drift shows up here."""

    def test_columns_relied_on_exist(self):
        for col in ("claim_id", "verdict", "integrity_status", "revision"):
            self.assertIn(col, CL.FIELDS)
        for col in ("claim_id", "verdict", "high_impact", "text", "cite_keys", "read_scope"):
            self.assertIn(col, IA.FIELDS)
        self.assertEqual({"yes", "partial", "no"} - CL.VERDICTS, set())
        self.assertEqual({"supported", "partial", "unsupported", "cannot-check", "not-a-claim"} - IA.VERDICTS, set())

    def test_fixture_claim_ledger_is_valid(self):
        led = self.ledger([claim_row("C1", "yes", self.tmp), claim_row("C2", "partial", self.tmp), claim_row("C3", "no", self.tmp)])
        code, out = run_tool(CLAIM_LEDGER_PY, "validate", led, "--root", self.tmp)
        self.assertEqual(code, 0, out)

    def test_fixture_manuscript_ledger_is_valid(self):
        led = self.ms([ms_row("C001", "supported"), ms_row("C002", "partial"), ms_row("C003", "unsupported")])
        code, out = run_tool(INTEGRITY_PY, "validate", led)
        self.assertEqual(code, 0, out)


class ClaimsCmd(Base):
    def test_extracts_claims_array(self):
        out = self.tmp / "claims.json"
        code, _, err = run("claims", self.contract(), "-o", out)
        self.assertEqual(code, 0, err)
        claims = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual([c["id"] for c in claims], ["C1", "C2", "C3"])
        self.assertIs(claims[0]["primary"], True)
        self.assertIs(claims[1]["primary"], False)
        self.assertEqual(claims[1]["anti_claim"], "")

    def test_output_matches_experiment_plan_claim_fields(self):
        plan = find_one("research/skills/experiment-plan/assets/experiment-cards.template.json")
        template_keys = set(json.loads(plan.read_text(encoding="utf-8"))["claims"][0])
        code, out, _ = run("claims", self.contract())
        self.assertEqual(code, 0)
        self.assertEqual(set(json.loads(out)[0]), template_keys)

    def test_template_file_is_rejected_not_accepted(self):
        code, _, err = run("claims", CONTRACTS / "PAPER_CONTRACT.md")
        self.assertEqual(code, 1)
        self.assertIn("placeholder", err)

    def test_errors(self):
        rows = [
            "| C01 | s | true | e | a | w |",
            "| C2 | s | maybe | e | a | w |",
            "| C2 | s | true |  | a | w |",
        ]
        code, _, err = run("claims", self.contract(rows))
        self.assertEqual(code, 1)
        for text in ("no zero padding", "primary must be true or false", "duplicate claim id", "minimum_convincing_evidence is required"):
            self.assertIn(text, err)

    def test_many_primaries_warn_only(self):
        rows = [f"| C{i} | s | true | e | a | w |" for i in (1, 2, 3)]
        code, _, err = run("claims", self.contract(rows))
        self.assertEqual(code, 0)
        self.assertIn("prefer at most two", err)

    def test_missing_table_and_file(self):
        p = self.tmp / "nope.md"
        p.write_text("# no table here\n", encoding="utf-8")
        self.assertEqual(run("claims", p)[0], 2)
        self.assertEqual(run("claims", self.tmp / "missing.md")[0], 2)


class GateCmd(Base):
    def test_statuses_and_exit_code(self):
        led = self.ledger([claim_row("C1", "yes", self.tmp), claim_row("C2", "partial", self.tmp, revision="on Z only")])
        code, out, _ = run("gate", self.contract(), led)
        self.assertEqual(code, 1)
        lines = {row.split()[0]: row for row in out.splitlines() if row.startswith("C")}
        self.assertIn("open", lines["C1"])
        self.assertIn("restricted", lines["C2"])
        self.assertIn("on Z only", lines["C2"])
        self.assertIn("untested", lines["C3"])

    def test_all_writable_exits_zero(self):
        led = self.ledger([claim_row("C1", "yes", self.tmp), claim_row("C2", "partial", self.tmp), claim_row("C3", "yes", self.tmp)])
        code, out, _ = run("gate", self.contract(), led)
        self.assertEqual(code, 0, out)

    def test_no_and_integrity_fail_and_unavailable_are_blocked(self):
        led = self.ledger([
            claim_row("C1", "no", self.tmp),
            claim_row("C2", "yes", self.tmp, integrity_status="fail"),
            claim_row("C3", "REVIEW_UNAVAILABLE", self.tmp),
        ])
        code, out, _ = run("gate", self.contract(), led)
        self.assertEqual(code, 1)
        for cid in ("C1", "C2", "C3"):
            line = next(row for row in out.splitlines() if row.startswith(cid))
            self.assertIn("blocked", line)

    def test_partial_without_revision_says_write_nothing(self):
        led = self.ledger([claim_row("C1", "partial", self.tmp, revision=""), claim_row("C2", "yes", self.tmp), claim_row("C3", "yes", self.tmp)])
        code, out, _ = run("gate", self.contract(), led)
        self.assertEqual(code, 1)
        self.assertIn("write nothing", out)

    def test_duplicate_claim_cannot_overwrite_blocked_row(self):
        led = self.ledger([claim_row("C1", "no", self.tmp), claim_row("C1", "yes", self.tmp)])
        code, _, err = run("gate", self.contract(), led)
        self.assertEqual(code, 2)
        self.assertIn("duplicate claim_id C1", err)

    def test_orphan_ledger_row_warns(self):
        led = self.ledger([claim_row(c, "yes", self.tmp) for c in ("C1", "C2", "C3", "C9")])
        _, out, _ = run("gate", self.contract(), led)
        self.assertIn("C9", out)
        self.assertIn("not a claim in the contract", out)


class CheckLinks(Base):
    def test_gate_and_links_share_integrity_and_proxy_ceilings(self):
        for fields, ceiling in [
            ({"integrity_status": "unavailable"}, "blocked"), ({"integrity_status": ""}, "blocked"),
            ({"integrity_status": "warn"}, "blocked"), ({"confidence": "low"}, "blocked"),
            ({"integrity_status": "warn", "reason": "unrelated trace reconciled"}, "open"),
            ({"eval_type": "synthetic_proxy"}, "restricted"),
            ({"eval_type": " SYNTHETIC_PROXY "}, "restricted"),
            ({"eval_type": "synthetic_proxy", "revision": "claim C1"}, "blocked"),
            ({"confidence": ""}, "blocked"),
            ({"eval_type": "synthetic_proxy", "revision": ""}, "blocked"),
        ]:
            with self.subTest(fields=fields):
                led = self.ledger([claim_row("C1", "yes", self.tmp, **fields)])
                _, report, _ = run("gate", "--json", self.contract(), led)
                self.assertEqual(json.loads(report)["scope"], "static")
                self.assertEqual(json.loads(report)["claims"][0]["status"], ceiling)
                ms = self.ms([ms_row("C001", "supported")])
                code, _, _ = run("check-links", ms, self.links([("C001", "C1")]), led)
                self.assertEqual(code, int(ceiling != "open"))


    def ledger3(self):
        return self.ledger([claim_row("C1", "yes", self.tmp), claim_row("C2", "partial", self.tmp), claim_row("C3", "no", self.tmp)])

    def test_clean(self):
        ms = self.ms([ms_row("C001", "supported"), ms_row("C002", "partial"), ms_row("C003", "unsupported")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C1"), ("C002", "C2"), ("C003", "C3")]), self.ledger3())
        self.assertEqual(code, 0, out)

    def test_supported_sentence_over_partial_claim_is_error(self):
        ms = self.ms([ms_row("C001", "supported")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C2")]), self.ledger3())
        self.assertEqual(code, 1)
        self.assertIn("exceeds the ceiling", out)

    def test_partial_without_revision_blocks_linked_claim(self):
        ms = self.ms([ms_row("C001", "partial")])
        led = self.ledger([claim_row("C1", "partial", self.tmp, revision="")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C1")]), led)
        self.assertEqual(code, 1)
        self.assertIn("exceeds the ceiling", out)

    def test_partial_or_supported_sentence_over_no_claim_is_error(self):
        for verdict in ("supported", "partial"):
            ms = self.ms([ms_row("C001", verdict)])
            code, out, _ = run("check-links", ms, self.links([("C001", "C3")]), self.ledger3())
            self.assertEqual(code, 1, verdict)
            self.assertIn("exceeds the ceiling", out)

    def test_cannot_check_and_not_a_claim_never_exceed(self):
        ms = self.ms([ms_row("C001", "cannot-check", notes="n"), ms_row("C002", "not-a-claim")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C3"), ("C002", "C3")]), self.ledger3())
        self.assertEqual(code, 0, out)

    def test_integrity_fail_lowers_ceiling_to_zero(self):
        led = self.ledger([claim_row("C1", "yes", self.tmp, integrity_status="fail")])
        ms = self.ms([ms_row("C001", "partial")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C1")]), led)
        self.assertEqual(code, 1)
        self.assertIn("exceeds the ceiling", out)

    def test_broken_links(self):
        ms = self.ms([ms_row("C001", "supported")])
        cases = {
            "no such row in the manuscript ledger": [("C099", "C1")],
            "no such row in the claim ledger": [("C001", "C7")],
            "appears more than once": [("C001", "C1"), ("C001", "C2")],
            "claim_ref should look like": [("C001", "C001")],
            "ms_claim_id should look like": [("C1", "C1")],
        }
        for text, pairs in cases.items():
            code, out, _ = run("check-links", ms, self.links(pairs), self.ledger3())
            self.assertEqual(code, 1, text)
            self.assertIn(text, out)

    def test_unlinked_high_impact_sentence_warns_only(self):
        ms = self.ms([ms_row("C001", "supported"), ms_row("C002", "supported")])
        code, out, _ = run("check-links", ms, self.links([("C001", "C1")]), self.ledger3())
        self.assertEqual(code, 0, out)
        self.assertIn("C002", out)
        self.assertIn("no link to a research claim", out)

    def test_missing_columns_exit_2(self):
        bad = self.tmp / "bad.csv"
        bad.write_text("a,b\n1,2\n", encoding="utf-8")
        code, _, err = run("check-links", bad, self.links([]), self.ledger3())
        self.assertEqual(code, 2)
        self.assertIn("missing columns", err)


if __name__ == "__main__":
    unittest.main()
