r"""Rhythm statistics for LaTeX prose: sentence-length variation, paragraph length, filler hits.

Usage: python prose_rhythm.py FILE.tex [--json]
Read-only: it reports candidates, it never edits. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

FILLERS = [
    "in order to", "it is worth noting that", "it should be noted that", "due to the fact that",
    "in the context of", "a large number of", "in spite of the fact that", "at the present time",
    "for the purpose of", "as mentioned above", "as previously discussed", "in this regard",
    "it is important to note that", "plays a crucial role", "a wide range of",
]
TRANSITIONS = ("However,", "Therefore,", "Moreover,", "Furthermore,", "Additionally,", "Thus,")


def prose_paragraphs(text: str) -> list[str]:
    text = re.sub(r"(?<!\\)%.*", "", text)
    text = re.sub(r"\\begin\{(equation|align|gather|multline|figure|table|tabular|lstlisting|verbatim|algorithm)\*?\}.*?\\end\{\1\*?\}", " ", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]", " ", text, flags=re.S)
    paras = []
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if not b or b.startswith("\\") and not re.search(r"[a-z]{3,}\s+[a-z]{3,}", re.sub(r"\\[a-zA-Z]+\*?(\{[^}]*\})?", "", b)):
            continue
        paras.append(b)
    return paras


def sentences(par: str) -> list[str]:
    p = re.sub(r"\\(?:cite|citep|citet|ref|cref|eqref|label)[a-z]*\*?(?:\[[^\]]*\])?\{[^}]*\}", "X", par)
    p = re.sub(r"\\[a-zA-Z]+\*?", "", p)
    p = re.sub(r"[{}$~]", " ", p)
    p = re.sub(r"\b(e\.g|i\.e|et al|Fig|Eq|Sec|Tab|vs|cf)\.", r"\1", p)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", p) if len(s.split()) >= 3]


def monotone_runs(lengths: list[int], tol: float = 0.25, run: int = 3) -> list[int]:
    hits, i = [], 0
    while i + run <= len(lengths):
        window = lengths[i:i + run]
        if max(window) - min(window) <= tol * max(window):
            hits.append(i)
        i += 1
    return hits


def analyze(text: str) -> dict:
    paras = prose_paragraphs(text)
    rep: dict = {"paragraphs": len(paras), "paragraph_sentence_counts": [], "monotone_sentence_runs": [],
                 "fillers": {}, "transitions": 0, "long_sentences": []}
    low = text.lower()
    for f in FILLERS:
        n = low.count(f)
        if n:
            rep["fillers"][f] = n
    rep["transitions"] = sum(text.count(t) for t in TRANSITIONS)
    for pi, par in enumerate(paras):
        ss = sentences(par)
        rep["paragraph_sentence_counts"].append(len(ss))
        lens = [len(s.split()) for s in ss]
        for i in monotone_runs(lens):
            rep["monotone_sentence_runs"].append({"paragraph": pi + 1, "start_sentence": i + 1, "words": lens[i:i + 3]})
        for s, n in zip(ss, lens):
            if n > 40:
                rep["long_sentences"].append({"paragraph": pi + 1, "words": n, "starts": " ".join(s.split()[:6])})
    c = rep["paragraph_sentence_counts"]
    rep["paragraph_length_stdev"] = round(statistics.pstdev(c), 2) if len(c) > 1 else 0.0
    return rep


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    p = Path(args.file)
    if not p.is_file():
        print(f"error: not a file: {p}", file=sys.stderr)
        return 2
    rep = analyze(p.read_text(encoding="utf-8", errors="replace"))
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0
    print(f"{p.name}: {rep['paragraphs']} prose paragraphs, paragraph-length stdev {rep['paragraph_length_stdev']} sentences")
    print(f"filler phrases: {sum(rep['fillers'].values())}  " + ", ".join(f"{k} x{v}" for k, v in rep["fillers"].items()))
    print(f"stock transitions at sentence start: {rep['transitions']}")
    print(f"runs of 3 similar-length sentences: {len(rep['monotone_sentence_runs'])}")
    for r in rep["monotone_sentence_runs"][:8]:
        print(f"  paragraph {r['paragraph']}, sentences {r['start_sentence']}-{r['start_sentence'] + 2}: {r['words']} words")
    for s in rep["long_sentences"][:5]:
        print(f"  long sentence ({s['words']} words) in paragraph {s['paragraph']}: \"{s['starts']} ...\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
