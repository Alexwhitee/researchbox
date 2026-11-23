#!/usr/bin/env python3
# Adapted from appautomaton/latex-arxiv-SKILL (arxiv-paper-writer/scripts/compile_paper.py),
# MIT License, Copyright (c) 2026 appautomaton. The page-count and label-parsing helpers
# derive from that file; main-file detection, project inspection, log triage, engine
# selection and exit-code contract are new in this project.
"""Inspect, compile and triage a LaTeX project. Standard library only.

  python compile_paper.py --project-dir DIR                 compile and triage
  python compile_paper.py --project-dir DIR --inspect       describe the project, no compile
  python compile_paper.py --parse-log DIR/main.log          triage an existing log, no compile
  add --json for machine-readable output, --strict to fail on overfull boxes,
  --report-page-counts [--references-start-label LABEL] for main-text pages.

Exit codes: 0 clean, 1 issues found (errors, undefined citations/references,
missing files, multiply defined labels; overfull boxes only with --strict),
2 cannot run (no TeX install, no main file, bad arguments).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

MAX_PRINT_LINE = 79  # TeX wraps log lines at this width; keys can straddle a break.


# ---------------------------------------------------------------- project inspection

def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def find_main_tex(project_dir: Path, explicit: str | None = None) -> Path | None:
    if explicit:
        p = (project_dir / explicit)
        return p if p.is_file() else None
    candidates = sorted(project_dir.glob("*.tex")) + sorted(project_dir.glob("*/*.tex"))
    roots = []
    for p in candidates:
        try:
            t = strip_comments(p.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if re.search(r"\\documentclass", t) and "\\begin{document}" in t:
            roots.append(p)
    for p in roots:
        if p.name == "main.tex":
            return p
    return roots[0] if roots else None


def inspect_project(main: Path) -> dict:
    base = main.parent
    text = strip_comments(main.read_text(encoding="utf-8", errors="replace"))
    info: dict = {"main": main.name, "dir": str(base)}
    m = re.search(r"\\documentclass\s*(?:\[([^\]]*)\])?\s*\{([^}]*)\}", text)
    info["documentclass"] = m.group(2).strip() if m else None
    info["class_options"] = [o.strip() for o in (m.group(1) or "").split(",") if o.strip()] if m else []
    packages: list[str] = []
    for pm in re.finditer(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text):
        packages += [p.strip() for p in pm.group(1).split(",") if p.strip()]
    info["packages"] = packages
    bib = {"backend": None, "style": None, "files": []}
    if "biblatex" in packages:
        bm = re.search(r"\\usepackage\s*\[([^\]]*)\]\s*\{biblatex\}", text)
        opts = bm.group(1) if bm else ""
        be = re.search(r"backend\s*=\s*(\w+)", opts)
        bib["backend"] = be.group(1) if be else "biber"
        bib["files"] = [f.strip() for f in re.findall(r"\\addbibresource\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text)]
    else:
        sm = re.search(r"\\bibliographystyle\s*\{([^}]*)\}", text)
        bib["style"] = sm.group(1).strip() if sm else None
        for bm2 in re.finditer(r"\\bibliography\s*\{([^}]*)\}", text):
            bib["files"] += [f.strip() for f in bm2.group(1).split(",") if f.strip()]
        bib["backend"] = "bibtex" if bib["files"] else None
    info["bibliography"] = bib
    missing_bib = []
    for f in bib["files"]:
        if not ((base / f).is_file() or (base / (f + ".bib")).is_file()):
            missing_bib.append(f)
    info["missing_bib_files"] = missing_bib
    inputs = [i.strip() for i in re.findall(r"\\(?:input|include)\s*\{([^}]*)\}", text)]
    info["inputs"] = inputs
    info["missing_inputs"] = [i for i in inputs if not ((base / i).is_file() or (base / (i + ".tex")).is_file())]
    gfx = [g.strip() for g in re.findall(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", text)]
    for inp in inputs:
        p = base / inp if (base / inp).is_file() else base / (inp + ".tex")
        if p.is_file():
            sub = strip_comments(p.read_text(encoding="utf-8", errors="replace"))
            gfx += [g.strip() for g in re.findall(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}", sub)]
    exts = ["", ".pdf", ".png", ".jpg", ".jpeg", ".eps"]
    info["missing_graphics"] = [g for g in gfx if not any((base / (g + e)).is_file() for e in exts)]
    cjk = {"fontspec", "ctex", "xeCJK", "unicode-math", "luatexja"}
    info["suggested_engine"] = "xelatex" if cjk & set(packages) or info["documentclass"] in ("ctexart", "ctexrep", "ctexbook") else "pdflatex"
    info["compile_tools"] = {t: shutil.which(t) for t in ("latexmk", "pdflatex", "xelatex", "lualatex", "bibtex", "biber")}
    return info


# ---------------------------------------------------------------- log triage

def unwrap_log(text: str) -> list[str]:
    """Rejoin log lines that TeX hard-wrapped at 79 characters."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        cur = lines[i]
        while len(cur) == MAX_PRINT_LINE and i + 1 < len(lines):
            i += 1
            cur += lines[i]
        out.append(cur)
        i += 1
    return out


RE_ERR_BANG = re.compile(r"^! (.*)")
RE_ERR_FLE = re.compile(r"^(.+?\.(?:tex|sty|cls|bbl|aux|def|cfg)):(\d+): (.*)")
RE_LINE_CTX = re.compile(r"^l\.(\d+)\s?(.*)")
RE_CITE = re.compile(r"Citation [`']([^'`]+)['`](?: on page \d+)? undefined(?: on input line (\d+))?")
RE_REF = re.compile(r"Reference [`']([^'`]+)['`](?: on page \d+)? undefined(?: on input line (\d+))?")
RE_MULTI = re.compile(r"Label [`']([^'`]+)['`] multiply defined")
RE_OVERFULL = re.compile(r"Overfull \\hbox \(([\d.]+)pt too wide\)(?: in paragraph at lines (\d+)--(\d+)| in alignment at lines (\d+)--(\d+)| detected at line (\d+))?")
RE_UNDERFULL = re.compile(r"Underfull \\[hv]box")
RE_NOFILE = re.compile(r"File [`']([^'`]+)['`] not found")
RE_PAGES = re.compile(r"Output written on .*?\((\d+)\s+pages?")
RE_BIBLATEX_CITE = re.compile(r"Package biblatex Warning: .*[Cc]itation ['`]([^'`]+)['`] undefined")


def parse_log(text: str) -> dict:
    res: dict = {"errors": [], "undefined_citations": [], "undefined_references": [],
                 "multiply_defined": [], "missing_files": [], "overfull": [],
                 "underfull_count": 0, "pages": None}
    lines = unwrap_log(text)
    for idx, line in enumerate(lines):
        m = RE_PAGES.search(line)
        if m:
            res["pages"] = int(m.group(1))
        m = RE_CITE.search(line) or RE_BIBLATEX_CITE.search(line)
        if m and "undefined" in line:
            ln = m.group(2) if m.lastindex and m.lastindex >= 2 else None
            res["undefined_citations"].append({"key": m.group(1), "line": int(ln) if ln else None})
            continue
        m = RE_REF.search(line)
        if m and "undefined" in line:
            res["undefined_references"].append({"key": m.group(1), "line": int(m.group(2)) if m.group(2) else None})
            continue
        m = RE_MULTI.search(line)
        if m:
            res["multiply_defined"].append(m.group(1))
            continue
        m = RE_OVERFULL.search(line)
        if m:
            start = m.group(2) or m.group(4) or m.group(6)
            res["overfull"].append({"pt": float(m.group(1)), "line": int(start) if start else None})
            continue
        if RE_UNDERFULL.search(line):
            res["underfull_count"] += 1
            continue
        m = RE_ERR_BANG.match(line)
        fle = RE_ERR_FLE.match(line)
        if m or fle:
            msg = m.group(1) if m else fle.group(3)
            file_ = fle.group(1) if fle else None
            lno = int(fle.group(2)) if fle else None
            if lno is None:
                for nxt in lines[idx + 1: idx + 8]:
                    lm = RE_LINE_CTX.match(nxt)
                    if lm:
                        lno = int(lm.group(1))
                        break
            nf = RE_NOFILE.search(msg)
            if nf:
                res["missing_files"].append({"file": nf.group(1), "line": lno})
            if msg.startswith("Emergency stop") or msg.startswith("==> Fatal error"):
                pass
            res["errors"].append({"message": msg.strip(), "file": file_, "line": lno})
    # A "! ..." error and its file:line:error twin describe one problem; keep the first.
    seen = set()
    uniq = []
    for e in res["errors"]:
        k = (e["message"], e["line"])
        if k not in seen:
            seen.add(k)
            uniq.append(e)
    res["errors"] = uniq
    return res


def parse_blg(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        if line.startswith(("Warning--I didn't find", "I couldn't open", "Warning--empty", "I found no \\")):
            out.append(line.strip())
        elif "error message" in line.lower() or line.startswith("---"):
            out.append(line.strip())
    return out


def has_issues(res: dict, strict: bool) -> bool:
    keys = ["errors", "undefined_citations", "undefined_references", "multiply_defined", "missing_files"]
    if any(res[k] for k in keys):
        return True
    return bool(strict and res["overfull"])


def format_report(res: dict, strict: bool, cap: int = 10) -> str:
    out: list[str] = []

    def section(title: str, items: list, fmt) -> None:
        if not items:
            return
        out.append(f"{title} ({len(items)}):")
        for it in items[:cap]:
            out.append("  - " + fmt(it))
        if len(items) > cap:
            out.append(f"  ... and {len(items) - cap} more")

    at = lambda ln: f" (line {ln})" if ln else ""
    section("Errors", res["errors"], lambda e: f"{e['message']}{at(e['line'])}" + (f" [{e['file']}]" if e["file"] else ""))
    section("Missing files", res["missing_files"], lambda e: f"{e['file']}{at(e['line'])}")
    section("Undefined citations", res["undefined_citations"], lambda e: f"{e['key']}{at(e['line'])}")
    section("Undefined references", res["undefined_references"], lambda e: f"{e['key']}{at(e['line'])}")
    section("Multiply defined labels", res["multiply_defined"], str)
    ov = sorted(res["overfull"], key=lambda o: -o["pt"])
    label = "Overfull hboxes" + ("" if strict else " (warning only)")
    section(label, ov, lambda o: f"{o['pt']}pt too wide{at(o['line'])}")
    if res["underfull_count"]:
        out.append(f"Underfull boxes: {res['underfull_count']} (informational)")
    if res["pages"] is not None:
        out.append(f"Pages: {res['pages']}")
    out.append("RESULT: " + ("ISSUES FOUND" if has_issues(res, strict) else "clean"))
    return "\n".join(out)


# ---------------------------------------------------------------- page counts (adapted)

def parse_braced_group(content: str, start_idx: int):
    if start_idx >= len(content) or content[start_idx] != "{":
        return None
    depth = 0
    i = start_idx + 1
    begin = i
    while i < len(content):
        ch = content[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            if depth == 0:
                return content[begin:i], i + 1
            depth -= 1
        i += 1
    return None


def parse_label_page(aux_path: Path, label: str) -> int | None:
    if not aux_path.exists():
        return None
    prefix = f"\\newlabel{{{label}}}"
    for line in aux_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith(prefix):
            continue
        brace = line.find("{", len(prefix))
        outer = parse_braced_group(line, brace) if brace != -1 else None
        if outer is None:
            continue
        content = outer[0]
        first = parse_braced_group(content, 0)
        if first is None:
            continue
        idx = first[1]
        while idx < len(content) and content[idx].isspace():
            idx += 1
        second = parse_braced_group(content, idx)
        if second and second[0].strip().isdigit():
            return int(second[0].strip())
    return None


def page_report(total: int | None, aux: Path, label: str) -> str:
    if total is None:
        return "page report: total page count not found in log"
    start = parse_label_page(aux, label)
    if start is None:
        return (f"page report: label '{label}' not found in {aux.name}; put \\label{{{label}}} "
                f"at the start of the bibliography to count main-text pages (total pages: {total})")
    return (f"page report: total {total}; references start on page {start}; "
            f"main text pages (excluding that page) {max(start - 1, 0)}, (including) {start}")


# ---------------------------------------------------------------- compile

def run(cmd: list[str], cwd: Path, timeout: int) -> int:
    try:
        r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode
    except subprocess.TimeoutExpired:
        print(f"timeout after {timeout}s: {' '.join(cmd)}", file=sys.stderr)
        return 124


def compile_project(main: Path, engine: str, timeout: int) -> tuple[bool, str]:
    """Return (ran, note). Raises nothing; the log is parsed by the caller."""
    d = main.parent
    stem = main.stem
    tools = {t: shutil.which(t) for t in ("latexmk", engine, "bibtex", "biber")}
    if not tools[engine]:
        return False, f"{engine} not found on PATH"
    flags = ["-interaction=nonstopmode", "-file-line-error"]
    if tools["latexmk"]:
        mode = {"pdflatex": "-pdf", "xelatex": "-xelatex", "lualatex": "-lualatex"}[engine]
        run([tools["latexmk"], mode, *flags, main.name], d, timeout)
        return True, f"latexmk {mode}"
    run([tools[engine], *flags, main.name], d, timeout)
    uses_biber = (d / f"{stem}.bcf").exists()
    if uses_biber and tools["biber"]:
        run([tools["biber"], stem], d, timeout)
    elif (d / f"{stem}.aux").exists() and "\\bibdata" in (d / f"{stem}.aux").read_text(encoding="utf-8", errors="replace"):
        if tools["bibtex"]:
            run([tools["bibtex"], stem], d, timeout)
        else:
            return True, f"{engine} only (bibtex not found; bibliography not built)"
    run([tools[engine], *flags, main.name], d, timeout)
    run([tools[engine], *flags, main.name], d, timeout)
    return True, f"{engine} + {'biber' if uses_biber else 'bibtex'}"


def main() -> int:
    ap = argparse.ArgumentParser(description="Inspect, compile and triage a LaTeX project.")
    ap.add_argument("--project-dir", default=".")
    ap.add_argument("--main", help="main .tex file relative to project dir (auto-detected if omitted)")
    ap.add_argument("--engine", choices=["auto", "pdflatex", "xelatex", "lualatex"], default="auto")
    ap.add_argument("--inspect", action="store_true", help="describe the project and exit")
    ap.add_argument("--parse-log", help="triage an existing .log file without compiling")
    ap.add_argument("--strict", action="store_true", help="treat overfull hboxes as failures")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--timeout", type=int, default=300, help="seconds per tool invocation")
    ap.add_argument("--report-page-counts", action="store_true")
    ap.add_argument("--references-start-label", default="ReferencesStart")
    args = ap.parse_args()

    if args.parse_log:
        log = Path(args.parse_log)
        if not log.is_file():
            print(f"error: log file not found: {log}", file=sys.stderr)
            return 2
        res = parse_log(log.read_text(encoding="utf-8", errors="replace"))
        print(json.dumps(res, indent=2) if args.json else format_report(res, args.strict))
        if args.report_page_counts and not args.json:
            print(page_report(res["pages"], log.with_suffix(".aux"), args.references_start_label))
        return 1 if has_issues(res, args.strict) else 0

    project = Path(args.project_dir).resolve()
    main_tex = find_main_tex(project, args.main)
    if main_tex is None:
        print(f"error: no main .tex file (with \\documentclass and \\begin{{document}}) found in {project}", file=sys.stderr)
        return 2
    info = inspect_project(main_tex)
    if args.inspect:
        print(json.dumps(info, indent=2))
        return 0

    engine = info["suggested_engine"] if args.engine == "auto" else args.engine
    ran, note = compile_project(main_tex, engine, args.timeout)
    if not ran:
        print(f"error: cannot compile: {note}.\n"
              "Install TeX Live, MiKTeX or MacTeX (latexmk recommended), or compile on Overleaf.\n"
              "Without a TeX install you can still run: --inspect, or --parse-log FILE for a log "
              "you obtained elsewhere (Overleaf: Logs and output files > Download logs).", file=sys.stderr)
        return 2
    log = main_tex.with_suffix(".log")
    if not log.is_file():
        print(f"error: compile ran ({note}) but {log.name} was not produced", file=sys.stderr)
        return 2
    res = parse_log(log.read_text(encoding="utf-8", errors="replace"))
    blg = main_tex.with_suffix(".blg")
    bib_notes = parse_blg(blg.read_text(encoding="utf-8", errors="replace")) if blg.is_file() else []
    if args.json:
        res["bibtex_notes"] = bib_notes
        res["compiled_with"] = note
        print(json.dumps(res, indent=2))
    else:
        print(f"compiled with: {note}")
        print(format_report(res, args.strict))
        for n in bib_notes[:10]:
            print(f"bib: {n}")
        if args.report_page_counts:
            print(page_report(res["pages"], main_tex.with_suffix(".aux"), args.references_start_label))
    return 1 if (has_issues(res, args.strict) or bib_notes) else 0


if __name__ == "__main__":
    sys.exit(main())
