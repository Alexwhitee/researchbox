# Log triage

## Table of contents

1. How to read the output
2. Fix order
3. Common messages and what they mean
4. Overfull and underfull boxes
5. Bibliography warnings
6. Without a TeX install

## 1. How to read the output

`compile_paper.py` rejoins log lines that TeX wrapped at 79 characters (long
citation keys otherwise appear cut), removes duplicate error twins, and
prints at most ten items per category. Exit codes: `0` clean, `1` issues found,
`2` could not run. Overfull boxes are warnings by default and become failures
with `--strict`. `--json` gives the same data for further processing.

## 2. Fix order

1. First fatal error. Everything after it may be a cascade.
2. Missing files (figures, inputs, `.bib`, `.sty`).
3. Undefined citations.
4. Undefined references and multiply defined labels.
5. Overfull boxes, largest first.
6. Rebuild. References settle after two or three runs; a clean second build is normal.

Change one group, rebuild, re-read. Do not batch unrelated fixes.

## 3. Common messages and what they mean

| Message | Usual cause | Action |
|---|---|---|
| Undefined control sequence | Typo, or a package or macro file not loaded | Check the named line; find where the macro should come from |
| File `x' not found | Wrong path, wrong case on Linux, extension | Match case and path to the file on disk |
| Missing $ inserted | Math symbol in text, or `_` `^` outside math | Wrap in `$...$` or escape the character |
| Runaway argument / File ended while scanning | Unbalanced braces or a missing `\end{...}` | Look above the reported line, not at it |
| LaTeX Error: Environment x undefined | Package for the environment is missing | Load the package the template expects |
| Option clash for package | Same package loaded with different options | Merge the options in one `\usepackage` |
| Citation `k' undefined | Key missing from `.bib`, typo, or bibliography not run | Compare keys; rebuild with the bibliography step |
| Reference `k' undefined | Label missing or first build | Rebuild once; then check the label |
| Label `k' multiply defined | Copy-pasted figure or section | Rename one label, then update its `\ref` |

## 4. Overfull and underfull boxes

Overfull means text sticks into the margin. Treat anything over a few points as
a layout bug; the causes and fixes are in `template-and-engine.md` section 5
(named here, not linked, to keep references one level deep). Underfull boxes
are informational unless the page looks visibly gappy.

## 5. Bibliography warnings

`parse_blg` surfaces BibTeX lines such as `I didn't find a database entry for
"key"` and `I couldn't open database file`. Those make the run exit 1 even when
the `.log` looks clean. For biber, read `main.blg` directly; biber errors are
not parsed by the script.

## 6. Without a TeX install

State that no build ran. Offer: (a) build on Overleaf and download the logs,
then run `--parse-log main.log`; (b) run `--inspect` for a static check of
paths, packages and bibliography setup; (c) review braces, environments and
labels by reading. Report these as static checks, never as a passing build.
