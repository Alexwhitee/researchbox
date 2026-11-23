# arXiv packaging

## Table of contents

1. Workflow
2. What goes in the archive
3. Preflight blockers
4. Pitfalls
5. Metadata for the submission form
6. Licensing and source hygiene

## 1. Workflow

1. Build cleanly with the engine arXiv will use (pdfLaTeX unless the source needs another).
2. Confirm the `.bbl` exists beside the main file (see section 3).
3. `python scripts/pack_arxiv.py --project-dir <dir>` for the preflight.
4. Resolve blockers. Read warnings.
5. `python scripts/pack_arxiv.py --project-dir <dir> --out paper.zip`.
6. Unzip into an empty folder and build from there. If it fails there, it fails on arXiv.
7. Hand the archive to the author. The author uploads it.

## 2. What goes in the archive

Only files the main document pulls in: the main `.tex`, every `\input` and
`\include` target, every graphic that is referenced, local `.sty`, `.cls`,
`.bst`, and the `.bbl`. The script derives this list from the source; it does
not copy the project folder wholesale. It does not flatten `\input` commands:
arXiv resolves them. Flatten only if the user asks or the process requires a
single file.

## 3. Preflight blockers

- Missing `\input` file or missing figure.
- Graphics in a format pdfLaTeX does not read (`.svg`, `.gif`, `.tif`, `.webp`); convert to PDF or PNG.
- BibTeX or biber project without a `.bbl`: arXiv does not run biber, so ship the generated `.bbl` and keep it in sync with the final text.
- Source larger than the documented size limit. Re-check the current limit on arXiv's submission help before upload; the script's value is a default, not a guarantee.

## 4. Pitfalls

- Case sensitivity: `Fig1.PNG` builds on Windows and fails on arXiv's Linux build.
- Spaces in file names break some toolchains; rename and update the `\includegraphics` path.
- Auxiliary files (`.aux`, `.log`, `.out`) do not belong in the archive.
- Hidden files and editor backups slip in when copying a folder by hand.
- Absolute paths and paths outside the project folder do not resolve.
- Oversized figures: downsample raster images to the resolution they print at; convert huge vector plots with many points to raster or simplify.
- Version mismatch: a `.bbl` produced by a different biblatex version can fail. Prefer the BibTeX path for arXiv when the template allows it.
- Hyperlink colors and `[review]` or `[anonymous]` class options left on from a review build.

## 5. Metadata for the submission form

Prepare, but do not decide for the author: title, authors in order, abstract as
plain text without LaTeX markup where possible, primary and cross-list
categories, comments field (page count, venue, "code at ..."), license choice,
MSC or ACM classes if applicable. Abstract text on the form must match the
paper. Category and license are the author's choices; surface the options only.

## 6. Licensing and source hygiene

arXiv serves the source publicly. Before packaging:

- delete `% TODO`, internal notes, reviewer discussion, and commented-out text that was not meant to be public (the script warns on TODO and FIXME in comments);
- disable revision macros and colored change marks (the script warns when `\todo`, `\hl` and common revision macros appear);
- remove private URLs, tokens, email threads pasted as comments;
- confirm each figure's reuse permission when it comes from another publication;
- check that the target journal or conference allows preprints before the author submits; policies differ.
