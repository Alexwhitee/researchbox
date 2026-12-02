#!/usr/bin/env python3
"""Run the paper-chain bookkeeping walkthrough with the real tools and write WALKTHROUGH.md.

Everything under fixtures/ is synthetic. The numbers mean nothing; they exist only so the
real validators have something to read. The walkthrough exercises contracts, claim ledger,
gate and link checks. It does not run any skill's model-side judgement.

  python run_walkthrough.py
"""

from __future__ import annotations

import csv
import glob
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIX = HERE / "fixtures"


def find(pattern: str) -> Path:
    hits = sorted(ROOT.glob(pattern))
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


LEDGER_MAP = ROOT / "contracts" / "ledger_map.py"
CLAIM_LEDGER = find("research/skills/result-to-claim/scripts/claim_ledger.py")
INTEGRITY = find("paper/skills/integrity-audit/scripts/integrity_tools.py")
VALIDATE_CARDS = find("research/skills/experiment-plan/scripts/validate_cards.py")
CARDS_TEMPLATE = find("research/skills/experiment-plan/assets/experiment-cards.template.json")
NAMES = {LEDGER_MAP: "ledger_map.py", CLAIM_LEDGER: "claim_ledger.py", INTEGRITY: "integrity_tools.py", VALIDATE_CARDS: "validate_cards.py"}

CONTRACT = """# PAPER_CONTRACT (synthetic example)

Synthetic: a made-up retrieval paper used only to exercise the bookkeeping.

## Claims

| id | statement | primary | minimum_convincing_evidence | anti_claim | where |
|---|---|---|---|---|---|
| C1 | Retriever R reaches higher exact match than baseline B on benchmark W | true | 3 seeds, same index and budget | the gain comes only from a larger index | Sec 4.1 |
| C2 | R answers faster than B in every deployment setting | false | latency in all three settings A, B, C | caching differences between the systems | Sec 4.2 |
| C3 | R transfers to a second corpus without retraining | false | exact match on corpus V with a frozen R | V overlaps the training data | Sec 4.3 |
"""

RESULTS = {"em": {"R": 41.2, "B": 38.7, "seeds": 3}, "latency_ms": {"setting_A": {"R": 120, "B": 180}}}

PAPER_V1 = r"""\section{Results}
Retriever R reaches 41.2 exact match on W, outperforming the baseline.
R is significantly faster than B across all settings.
R transfers to corpus V without retraining, reaching 38.0 exact match.
"""

PAPER_V2 = r"""\section{Results}
Retriever R reaches 41.2 exact match on W, outperforming the baseline.
R is faster than B in setting A, where it was measured.
"""


def run(args, cwd=FIX):
    cmd = [sys.executable, "-I", *map(str, args)]
    cp = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    shown = " ".join(NAMES.get(Path(a), str(a)) if isinstance(a, Path) else str(a) for a in args)
    return shown, cp.returncode, (cp.stdout + cp.stderr).strip()


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def claim_rows():
    import importlib.util
    spec = importlib.util.spec_from_file_location("cl", CLAIM_LEDGER)
    cl = importlib.util.module_from_spec(spec)
    sys.modules["cl"] = cl
    spec.loader.exec_module(cl)
    base = dict.fromkeys(cl.FIELDS, "")
    c1 = {**base, "claim_id": "C1", "claim": "R reaches higher EM than B on W", "n_datasets": "1", "n_seeds": "3", "value": "41.2",
          "evidence_pointer": "results/main.json#em", "raw_output_read": "Y", "eval_type": "real_gt", "integrity_status": "pass",
          "verdict": "yes", "confidence": "medium", "supports": "+2.5 EM over B on W, 3 seeds", "does_not_support": "other datasets",
          "missing_evidence": "ablation of index size", "revision": "keep, scoped to W", "next_step": "experiment-plan: index-size ablation"}
    c2 = {**base, "claim_id": "C2", "claim": "R answers faster than B in every deployment setting", "n_datasets": "1", "n_seeds": "1",
          "value": "120", "evidence_pointer": "results/main.json#latency_ms", "raw_output_read": "Y", "eval_type": "real_gt",
          "integrity_status": "pass", "verdict": "partial", "confidence": "medium", "supports": "faster in setting A only",
          "does_not_support": "settings B and C were not measured", "missing_evidence": "latency in settings B and C",
          "revision": "R is faster than B in setting A", "next_step": "experiment-plan: add settings B and C"}
    c3 = {**base, "claim_id": "C3", "claim": "R transfers to corpus V without retraining", "n_datasets": "1", "n_seeds": "1", "value": "",
          "evidence_pointer": "", "raw_output_read": "N", "eval_type": "real_gt", "integrity_status": "pass",
          "verdict": "no", "confidence": "low", "reason": "evidence_not_found", "supports": "", "does_not_support": "no run on corpus V exists",
          "missing_evidence": "any run on V", "revision": "drop the claim or run it", "next_step": "experiment-plan: add the transfer run"}
    return cl.FIELDS, [c1, c2, c3]


def ms_ledger(extract_csv: Path, out_csv: Path, verdicts: dict[str, tuple[str, str]]):
    """Fill the extracted manuscript ledger. verdicts: keyword in sentence -> (verdict, evidence quote)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("ia", INTEGRITY)
    ia = importlib.util.module_from_spec(spec)
    sys.modules["ia"] = ia
    spec.loader.exec_module(ia)
    rows = list(csv.DictReader(open(extract_csv, encoding="utf-8")))
    out = []
    for r in rows:
        for key, (verdict, quote) in verdicts.items():
            if key in r["text"]:
                r.update(verdict=verdict, read_scope="own-results", evidence_pointer="results/main.json", evidence_quote=quote,
                         notes="narrower than the sentence: only setting A was measured" if verdict == "partial" else "n")
        out.append(r)
    write_csv(out_csv, ia.FIELDS, out)
    return out


def add_manual_row(csv_path: Path, **row):
    """Append a ledger row by hand: the extractor is lexical and skips sentences with no number or strength word."""
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    fields = list(rows[0].keys())
    rows.append({k: row.get(k, "") for k in fields})
    write_csv(csv_path, fields, rows)
    return rows


def links_for(rows, mapping: dict[str, str], out_csv: Path):
    pairs = [(r["claim_id"], mapping[k]) for r in rows for k in mapping if k in r["text"]]
    write_csv(out_csv, ["ms_claim_id", "claim_ref"], [{"ms_claim_id": a, "claim_ref": b} for a, b in pairs])
    return pairs


def block(title, steps):
    out = [f"### {title}\n"]
    for shown, code, text in steps:
        out.append(f"```\n$ {shown}\n{text}\n[exit {code}]\n```\n")
    return "\n".join(out)


def generate() -> int:
    FIX.mkdir(exist_ok=True)
    (FIX / "results").mkdir(exist_ok=True)
    (FIX / "PAPER_CONTRACT.md").write_text(CONTRACT, encoding="utf-8")
    (FIX / "results" / "main.json").write_text(json.dumps(RESULTS, indent=1), encoding="utf-8")
    (FIX / "paper_v1.tex").write_text(PAPER_V1, encoding="utf-8")
    (FIX / "paper_v2.tex").write_text(PAPER_V2, encoding="utf-8")
    fields, rows = claim_rows()
    write_csv(FIX / "claim-ledger.csv", fields, rows)

    doc = ["# Walkthrough: contract, claim ledger, gate and manuscript checks\n",
           "Generated by `run_walkthrough.py` with the real tools. **All fixtures under `fixtures/` are synthetic**: a made-up "
           "retrieval paper whose numbers mean nothing. This exercises the bookkeeping between chains only. It does not run any "
           "skill's model-side judgement, any experiment, or the thesis chain's `thesis-reviewer` reconciliation (that is a "
           "reading task, not a script).\n"]

    # 1 contract -> claims -> experiment cards
    s1 = run([LEDGER_MAP, "claims", "PAPER_CONTRACT.md", "-o", "claims.json"])
    claims = json.loads((FIX / "claims.json").read_text(encoding="utf-8"))
    cards = json.loads(CARDS_TEMPLATE.read_text(encoding="utf-8"))
    cards["claims"] = claims
    cards["cards"][0]["claim_id"] = "C1"
    (FIX / "experiment_cards.json").write_text(json.dumps(cards, ensure_ascii=False, indent=1), encoding="utf-8")
    s1b = run([VALIDATE_CARDS, "experiment_cards.json"])
    doc.append(block("1. Contract to experiment plan (E chain entry)", [s1, s1b]))
    doc.append("The contract's claims table becomes the `claims` block of `experiment_cards.json`; `validate_cards.py` accepts it and "
               "warns that C2 and C3 have no experiment card yet, which is the right thing to say.\n")

    # 2 claim ledger validated, then the gate
    v = run([CLAIM_LEDGER, "validate", "claim-ledger.csv", "--root", "."])
    g = run([LEDGER_MAP, "gate", "PAPER_CONTRACT.md", "claim-ledger.csv"])
    doc.append(block("2. Claim ledger and the writing gate (E chain exit)", [v, g]))
    doc.append("C1 may be written as established, C2 only in the ledger's narrower wording, C3 not at all. "
               "`gate` exits 1 here because C3 is blocked; that is information for the writer, not a crash.\n")

    # 3 first draft: overclaiming sentences
    e1 = run([INTEGRITY, "extract", "paper_v1.tex", "--out", "ms-extract-v1.csv"])
    rows1 = ms_ledger(FIX / "ms-extract-v1.csv", FIX / "ms-ledger-v1.csv", {
        "41.2 exact match": ("supported", "\"em\": {\"R\": 41.2"),
        "significantly faster": ("supported", "latency_ms setting_A R 120 B 180"),
        "transfers to corpus V": ("supported", "38.0 exact match corpus V"),
    })
    pairs1 = links_for(rows1, {"41.2 exact match": "C1", "significantly faster": "C2", "transfers to corpus V": "C3"}, FIX / "links-v1.csv")
    iv1 = run([INTEGRITY, "validate", "ms-ledger-v1.csv"])
    ck1 = run([LEDGER_MAP, "check-links", "ms-ledger-v1.csv", "links-v1.csv", "claim-ledger.csv"])
    doc.append(block("3. First draft (P chain claim check)", [e1, iv1, ck1]))
    doc.append("The manuscript ledger is well formed (`integrity_tools.py validate` passes), yet two sentences claim more than the claim "
               "ledger allows. `check-links` catches both: a `supported` sentence over the `partial` claim C2, and a `supported` sentence "
               "over the `no` claim C3. Note the two id spaces: manuscript rows are `C001...`, research claims are `C1...`.\n")

    # 4 revised draft
    e2 = run([INTEGRITY, "extract", "paper_v2.tex", "--out", "ms-extract-v2.csv"])
    ms_ledger(FIX / "ms-extract-v2.csv", FIX / "ms-ledger-v2.csv", {
        "41.2 exact match": ("supported", "\"em\": {\"R\": 41.2"),
    })
    rows2 = add_manual_row(
        FIX / "ms-ledger-v2.csv", claim_id="C002", file="paper_v2.tex", line="3", section="Results", kind="strength",
        high_impact="N", text="R is faster than B in setting A, where it was measured.", read_scope="own-results",
        verdict="partial", evidence_pointer="results/main.json", evidence_quote="latency_ms setting_A R 120 B 180",
        notes="narrower than the original claim: only setting A was measured")
    links_for(rows2, {"41.2 exact match": "C1", "faster than B in setting A": "C2"}, FIX / "links-v2.csv")
    iv2 = run([INTEGRITY, "validate", "ms-ledger-v2.csv"])
    ck2 = run([LEDGER_MAP, "check-links", "ms-ledger-v2.csv", "links-v2.csv", "claim-ledger.csv"])
    doc.append(block("4. Revised draft", [e2, iv2, ck2]))
    doc.append("The C2 sentence is narrowed to the ledger's `revision` wording and the C3 sentence is removed. The extractor is lexical "
               "and found only one candidate this time: the narrowed C2 sentence has no number and no strength word, so it never "
               "entered the ledger. `integrity-audit` says to read for such sentences and add rows by hand; the walkthrough adds "
               "C002 by hand (verdict `partial`, linked to C2), which is why the link table now has two rows. Without that step "
               "the sentence would have escaped `check-links` altogether. Both checks pass. This is the loop the pipeline "
               "describes: a sentence that outruns its row sends the work back to the draft, or to the experiment chain if the "
               "evidence itself has to grow.\n")

    # 5 resume the same project from disk and trace a claim that changed.
    write_csv(FIX / "claim-ledger-before-review.csv", fields, [
        {**row, "verdict": "yes", "revision": "prior draft wording"} if row["claim_id"] == "C2" else row for row in rows
    ])
    write_csv(FIX / "visual-links.csv", ["claim_ref", "artifact", "location"], [
        {"claim_ref": "C2", "artifact": "group-meeting.md", "location": "slide 3"},
        {"claim_ref": "", "artifact": "group-meeting.md", "location": "slide 4, unlinked comparison"},
    ])
    impact = run([LEDGER_MAP, "impact", "C2", "ms-ledger-v1.csv", "links-v1.csv", "--visual-links", "visual-links.csv"])
    assert impact[1] == 0 and "paper_v1.tex" in impact[2] and "visual group-meeting.md slide 3" in impact[2]
    assert "manual group-meeting.md slide 4" in impact[2]
    progress = (FIX / "PIPELINE.md").read_text(encoding="utf-8")
    raw = json.loads((FIX / "results/main.json").read_text(encoding="utf-8"))
    assert "C3" in progress and "missing" in progress and "experiment-plan" in progress
    assert str(raw["latency_ms"]["setting_A"]["R"]) in progress
    doc.append(block("5. Resume and trace a correction across the draft and meeting slides", [impact]))
    doc.append("Start a fresh session with [the project log](fixtures/PIPELINE.md). The next step is to plan latency "
               "comparisons for B and C, the transfer claim C3 stays on hold for missing corpus V evidence, and the "
               "120 ms observation refers only to setting A. Review [the meeting source](fixtures/group-meeting.md) "
               "and [the reader-check fixture](fixtures/reader-check.svg). The figure's initial title draws a dataset-wide "
               "conclusion from four selected failures, and the series label RZ2 is opaque. A scoped title describes four "
               "illustrative failures, with the internal label expanded or removed if its meaning is unavailable.\n")

    doc.append("## What this does and does not show\n\n"
               "- Shows: ids carry from contract to cards to ledger; the gate and the ceiling rule behave as documented; the real "
               "validators accept the fixtures.\n"
               "- Does not show: that any claim is actually supported (the data is synthetic), that `integrity-audit` or "
               "`result-to-claim` judge well when a model runs them, or that the Chinese thesis chain reconciles claims correctly "
               "(`thesis-reviewer` does that by reading, with no script behind it).\n")
    (HERE / "WALKTHROUGH.md").write_text("\n".join(doc), encoding="utf-8")
    codes = {"claims": s1[1], "validate_cards": s1b[1], "claim_ledger validate": v[1], "gate": g[1],
             "ms validate v1": iv1[1], "check-links v1": ck1[1], "ms validate v2": iv2[1], "check-links v2": ck2[1]}
    print(codes)
    expect = {"claims": 0, "validate_cards": 0, "claim_ledger validate": 0, "gate": 1, "ms validate v1": 0,
              "check-links v1": 1, "ms validate v2": 0, "check-links v2": 0}
    bad = {k: (codes[k], expect[k]) for k in expect if codes[k] != expect[k]}
    if bad:
        print("UNEXPECTED exit codes (got, expected):", bad)
        return 1
    print("walkthrough ok")
    return 0


def main() -> int:
    # Keep the line endings of checked-in walkthrough files on regeneration.
    crlf_files = [path for path in (HERE / "WALKTHROUGH.md", *FIX.rglob("*"))
                  if path.is_file() and b"\r\n" in path.read_bytes()]
    try:
        return generate()
    finally:
        for path in crlf_files:
            raw = path.read_bytes()
            normalized = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            if raw != normalized:
                path.write_bytes(normalized)


if __name__ == "__main__":
    sys.exit(main())
