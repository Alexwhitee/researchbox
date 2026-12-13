"""Numerical ceilings for statements linked to a managed result."""
from __future__ import annotations

import math
import re

from workflow_state import require


# Identify reported quantities, excluding citation indices, identifiers and dates with a year cue.
NUMBER = re.compile(r"(?<![a-zA-Z0-9_.])[-+−]?(?:\d+(?:,\d{3})*(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?(?![0-9_])")
CITATION = re.compile(r"\[\d+(?:\s*[,–-]\s*\d+)*\]|\\(?:cite\w*|ref|label)\{[^{}]*\}")


def quantity_values(effect, before, after):
    """Values in the displayed unit. A percentage change is distinct from percentage points."""
    percent = after.startswith(("%", "％", "percent")) and not after.startswith("percentage point")
    points = after.startswith(("percentage point", "pp", "个百分点"))
    if "test" in effect:
        if points or percent:
            return []
        if re.search(r"(?:at most|at least|limit|threshold|不超过|至少)\s*$", before):
            return [effect["limit"]] if "limit" in effect else []
        return [effect["value"]]

    candidate, baseline = effect["candidate"], effect["baseline"]
    difference = candidate - baseline
    relative = re.search(r"(?:\bby|improvement|gain|increase|decrease|reduction|提升|降低|提高|下降|减少|增加|上升)\s*(?:of|了|为|=|:)?\s*$", before)
    if re.search(r"(?:increase[sd]?|improve[sd]?|rise[sn]?|rose|gain(?:ed)?|提升|提高|上升|增加)(?:\s+(?:of|by))?\s*(?:了|为)?$", before):
        require(difference > 0, "numeric increase contradicts measured direction")
    if re.search(r"(?:decrease[sd]?|reduce[sd]?|reduction|fell|drops?|dropped|降低|减少|下降)(?:\s+(?:of|by))?\s*(?:了|为)?$", before):
        require(difference < 0, "numeric decrease contradicts measured direction")
    if points:
        return [effect["delta"] * 100] if effect["fraction"] else []
    if after.startswith(("×", "times")) or re.search(r"(?:ratio|比值)\s*(?:of|=|为)?\s*$", before):
        return [candidate / baseline] if baseline else []
    if re.search(r"(?:\bfrom|baseline|基线|从)\s*(?:of|was|is|为|=|:)?\s*$", before):
        values = [baseline]
    elif re.search(r"(?:\bto|candidate|reaches|achieves|达到|到|候选)\s*(?:of|was|is|为|=|:)?\s*$", before):
        values = [candidate]
    elif relative or re.search(r"(?:delta|差值)\s*[=:为]?\s*$", before) or after.startswith(("point", "分")):
        if percent:
            return [effect["delta"] / abs(baseline) * 100] if baseline else []
        return [effect["delta"] if relative else difference]
    else:
        values = [candidate, baseline]
    if percent:
        return [n * 100 for n in values] if effect["fraction"] else []
    return values


def check_quantities(sentence, effect):
    text = CITATION.sub(" ", sentence).casefold().replace(r"\%", "%")
    for match in NUMBER.finditer(text):
        before, after = text[:match.start()].rstrip(), text[match.end():].lstrip()
        literal = match.group().replace("−", "-").replace(",", "")
        if re.fullmatch(r"(?:19|20)\d\d", literal) and (after.startswith("年") or
                re.search(r"(?:\bin|\bsince|\bduring|\()$", before)):
            continue
        if re.search(r"\b(?:figure|fig\.|table|section|eq\.)$", before):
            continue
        allowed = quantity_values(effect, before, after)
        # Compare at the printed precision. Never round a nonzero result all the way to zero.
        places = len(literal.partition(".")[2])
        value = float(literal)
        require(math.isfinite(value) and any(
            math.isfinite(n) and (n == value or (value != 0 and "e" not in literal
                                                and round(n, places) == value))
            for n in allowed), f"numeric claim {literal} does not match the registered quantity or unit")


def check_meaning(sentence, effect):
    text = CITATION.sub(" ", sentence).casefold()
    if "candidate" in effect:
        inc = re.search(r"\b(increase[sd]?|raise[sd]?|rose|higher)\b|提高|升高|增加|上升", text)
        dec = re.search(r"\b(decrease[sd]?|reduce[sd]?|fell|lower)\b|下降|降低|减少", text)
        require(not (inc and effect["candidate"] <= effect["baseline"] or
                     dec and effect["candidate"] >= effect["baseline"]), "direction contradicts evidence")
    require(not re.search(r"\b(all|every|any) (datasets?|settings?|benchmarks?)\b|universally|"
                          r"eliminates? errors|所有数据集|全部场景|任何条件|消除错误", text),
            "unverified generalization")
    require(not re.search(r"\b(causes?|causal(?:ly)?)\b|因果|导致", text), "unsupported causal inference")
    if re.search(r"\bsignificant(?:ly)?\b|显著", text):
        require(effect.get("outcome") == "supported", "unverified statistical significance")
