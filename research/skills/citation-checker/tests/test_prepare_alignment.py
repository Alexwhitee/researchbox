"""prepare_alignment.py: finds citations, sentences and evidence; judges nothing, edits nothing."""
import json
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "review_alignment" / "prepare_alignment.py"

TEX = r"""\documentclass{article}
\begin{document}
\section{Related work}
Transformers rely on self-attention \cite{vaswani2017} and have replaced recurrence in most NLP systems.
Graph neural networks were first proposed for fault diagnosis in 2010 \cite{doe2010,ghost2020}.

Rice yields grew steadily over the decade \citep{agro2019}.
% commented out \cite{commented2000}
\bibliography{topic}
\end{document}
"""
BIB = """@article{vaswani2017, title={Attention Is All You Need}, author={Vaswani, Ashish}, year={2017}, journal={NeurIPS}, abstract={We propose the Transformer, based solely on attention mechanisms.}}
@article{doe2010, title={Fault diagnosis with rule systems}, author={Doe, J}, year={2010}, journal={J. Eng}}
@article{agro2019, title={Rice yield trends}, author={Lee, K}, year={2019}, journal={Agro}, abstract={Yield data from 2009 to 2018.}}
"""


def _run(work: Path, *extra):
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(SCRIPT), "--work-dir", str(work), *extra],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def test_prepare_alignment_records_evidence_levels_and_missing_keys(tmp_path):
    (tmp_path / "topic_review.tex").write_text(TEX, encoding="utf-8")
    (tmp_path / "topic.bib").write_text(BIB, encoding="utf-8")
    cp = _run(tmp_path)
    assert cp.returncode == 0, cp.stderr
    data = json.loads((tmp_path / "alignment_input.json").read_text(encoding="utf-8"))

    assert [c["bibkey"] for c in data["citations"]] == ["vaswani2017", "doe2010", "ghost2020", "agro2019"]
    assert "Transformers rely on self-attention" in data["citations"][0]["sentence"]
    assert "commented2000" not in data["papers"]

    papers = data["papers"]
    assert papers["vaswani2017"]["evidence"] == "abstract"
    assert papers["doe2010"]["evidence"] == "title_only"
    assert papers["ghost2020"]["missing_in_bib"] is True and papers["ghost2020"]["evidence"] == "none"
    joined = " ".join(data["warnings"])
    assert "ghost2020" in joined and "doe2010" in joined


def test_prepare_alignment_rejects_path_arguments_and_missing_files(tmp_path):
    (tmp_path / "a.tex").write_text(TEX, encoding="utf-8")
    cp = _run(tmp_path)  # no .bib present
    assert cp.returncode == 2 and "no .bib" in cp.stderr
    (tmp_path / "t.bib").write_text(BIB, encoding="utf-8")
    cp = _run(tmp_path, "--tex", "../a.tex")
    assert cp.returncode != 0 and "not a path" in cp.stderr
