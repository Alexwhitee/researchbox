#!/usr/bin/env python3
"""Structural check for a research-idea report (contract research-idea-report-v3).

  python check_idea_report.py REPORT.md [--json]

Checks structure only: frontmatter, required sections per outcome, candidate fields,
falsifiability wording, citation/reference consistency, leaked working-directory paths.
It cannot judge whether the science is sound; see references/merit-audit.md for that.
Exit 0 when there are no errors, 1 otherwise, 2 for unreadable input. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

OUTCOMES = ("recommended", "no_qualified", "insufficient")
STATUS_KEYS = ("exploration", "novelty", "review")
STATUS_VALUES = {
    "exploration": {"complete", "incomplete"},
    "novelty": {"complete", "incomplete", "not_required"},
    "review": {"complete", "incomplete", "self-review"},
}
BOOL_KEYS = ("artifact_ready", "execution_recorded", "evidence_sufficient", "claim_eligible")
COMMON_SECTIONS = ["结论与研究目标", "研究脉络 map 摘要", "候选评估", "查新摘要", "风险与下一步", "References"]
OUTCOME_SECTIONS = {
    "recommended": ["推荐与投入排序"],
    "no_qualified": ["淘汰理由与重启条件"],
    "insufficient": ["证据缺口与恢复位置"],
}
CANDIDATE_FIELDS = [
    "科学问题", "可证伪科学假设", "关键预测", "反证路径", "价值与非平凡性",
    "创新性与颠覆潜力", "最近工作与实质增量", "最强替代方向", "判断可信度与近期投入",
    "脉络依据", "查新结论",
]
FALSIFIABLE_TERMS = ("可证伪", "反证", "推翻")
FORBIDDEN = [r"\.bensz-api", r"\.parallel-vibe", r"agent-reviews", r"manifest\.json", r"latest-run"]
PLACEHOLDER = re.compile(r"\{[^{}\n]{1,80}\}")


def split_frontmatter(text: str):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None, text
    meta: dict = {}
    cur = None
    for line in m.group(1).splitlines():
        if re.match(r"^\s+\S", line) and cur:
            k, _, v = line.strip().partition(":")
            meta.setdefault(cur, {})
            if isinstance(meta[cur], dict):
                meta[cur][k.strip()] = v.strip()
            continue
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        meta[k] = v if v else {}
        cur = k
    return meta, text[m.end():]


def sections(body: str) -> dict[str, str]:
    out: dict[str, str] = {}
    heads = list(re.finditer(r"^##[ \t]+(.+?)[ \t]*$", body, re.M))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        out[h.group(1).strip()] = body[h.end():end]
    return out


def candidate_blocks(section: str) -> list[tuple[str, str]]:
    heads = list(re.finditer(r"^###[ \t]+(.+?)[ \t]*$", section, re.M))
    blocks = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(section)
        blocks.append((h.group(1), section[h.end():end]))
    return blocks


def check(text: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    meta, body = split_frontmatter(text)
    if meta is None:
        return ["missing YAML frontmatter"], warnings
    if meta.get("report_contract") != "research-idea-report-v3":
        errors.append("report_contract must be research-idea-report-v3")
    outcome = meta.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome must be one of {OUTCOMES}, got {outcome!r}")
        outcome = None
    for k in STATUS_KEYS:
        if meta.get(k) not in STATUS_VALUES[k]:
            errors.append(f"{k} must be one of {sorted(STATUS_VALUES[k])}, got {meta.get(k)!r}")
    for k in BOOL_KEYS:
        if meta.get(k) not in ("true", "false"):
            errors.append(f"{k} must be true or false")
    if outcome == "recommended" and meta.get("claim_eligible") == "true" and meta.get("novelty") != "complete":
        errors.append("recommended with claim_eligible: true requires novelty: complete")
    if outcome == "insufficient" and meta.get("claim_eligible") == "true":
        errors.append("insufficient cannot be claim_eligible")
    if meta.get("review") == "self-review" and meta.get("claim_eligible") == "true":
        errors.append("a self-review cannot carry claim_eligible: true; state the limitation instead")

    secs = sections(body)
    required = COMMON_SECTIONS + (OUTCOME_SECTIONS[outcome] if outcome else [])
    for s in required:
        if s not in secs:
            errors.append(f"missing section: ## {s}")
    for other, names in OUTCOME_SECTIONS.items():
        if outcome and other != outcome:
            for s in names:
                if s in secs:
                    errors.append(f"section ## {s} belongs to outcome {other}, not {outcome}")
    names = list(secs)
    if "References" in secs and names and names[-1] != "References":
        errors.append("## References must be the last second-level section")

    cands = candidate_blocks(secs.get("候选评估", ""))
    if outcome == "recommended":
        if not cands:
            errors.append("recommended needs at least one candidate under ## 候选评估 (### C1 ...)")
        for title, blk in cands:
            for f in CANDIDATE_FIELDS:
                m = re.search(rf"\*\*{re.escape(f)}\*\*[：:]\s*(.+)", blk)
                if not m or len(m.group(1).strip()) < 6:
                    errors.append(f"candidate '{title}': field **{f}** missing or empty")
            if not any(t in blk for t in FALSIFIABLE_TERMS):
                errors.append(f"candidate '{title}': no falsifiability wording ({'/'.join(FALSIFIABLE_TERMS)})")
    elif outcome == "no_qualified" and cands:
        errors.append("no_qualified must not keep candidate headings; use a table of rejected candidates")

    refs_text = secs.get("References", "")
    ref_ids = set(re.findall(r'<a id="ref-(\d+)"></a>\s*\[\d+\]', refs_text))
    main_text = body.replace(refs_text, "")
    cited = set(re.findall(r"\[\d+\]\(#ref-(\d+)\)", main_text))
    for c in sorted(cited - ref_ids, key=int):
        errors.append(f"citation [{c}](#ref-{c}) has no entry in ## References")
    for r in sorted(ref_ids - cited, key=int):
        warnings.append(f"reference {r} is never cited in the text")
    if ref_ids and sorted(map(int, ref_ids)) != list(range(1, len(ref_ids) + 1)):
        errors.append("reference numbers must be consecutive from 1")
    rmap = meta.get("reference_map")
    if isinstance(rmap, dict) and rmap and ref_ids:
        if set(rmap.values()) != ref_ids:
            warnings.append("reference_map values do not match the numbered references")
    if "待核验" in refs_text:
        warnings.append("some references are marked 待核验 (unverified); shrink the claims that depend on them")

    for pat in FORBIDDEN:
        if re.search(pat, text):
            errors.append(f"leaks an internal working path/file name matching {pat!r}")
    left = PLACEHOLDER.findall(re.sub(r"```.*?```", "", body, flags=re.S))
    if left:
        warnings.append(f"possible unfilled placeholder(s): {left[:3]}")
    if "TODO" in text:
        errors.append("contains TODO")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Structural check for a research-idea report.")
    ap.add_argument("report")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.report).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {a.report}: {e}", file=sys.stderr)
        return 2
    errors, warnings = check(text)
    if a.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "ok": not errors}, ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print("ERROR:", e)
        for w in warnings:
            print("WARNING:", w)
        print("OK" if not errors else f"FAIL: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
