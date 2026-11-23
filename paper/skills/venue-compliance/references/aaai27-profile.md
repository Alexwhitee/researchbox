# AAAI 2027 worked profile

## Table of contents

1. Provenance and how far to trust this file
2. Stage matrix
3. Fields the Author Kit does not settle
4. Preamble and source rules
5. Structure and order
6. Citations and references
7. Figures, tables, captions
8. PDF checks
9. Final package (camera-ready)
10. Running the script

## 1. Provenance and how far to trust this file

Everything below was read from the open-source project Great-AAAI-Writing-Skills
(rules JSON, `compliance-quick.md`, `03-aaai-format-compliance.md`), which in turn
cites the AAAI-27 Author Kit files `AnonymousSubmission2027.tex` and
`CameraReady2027.tex`. This skill did not read the Author Kit itself. Before relying on
any line, open the current official Author Kit and the call for the specific event and
track. If they disagree with this file, the official files win and the script's
`aaai27-format-rules.json` needs updating.

## 2. Stage matrix

| Check | `anonymous` | `camera-ready` | `checklist` | `final-package` |
|---|---|---|---|---|
| `aaai2027` option | `[submission]` required | no `submission` option | per the official checklist template | main file must be the camera-ready one |
| Author block | `Anonymous Submission`, empty `\affiliations{}` | real authors and affiliations | not judged | matches camera-ready PDF and source |
| `links` block | allowed, each URL must be identity-safe | allowed | not applicable | target files match the paper |
| First-page slug | style-generated review notice kept; no final copyright notice | style-generated copyright slug kept | per template | must not be stripped when packaging |
| PDF metadata | strip identifying fields | per publication requirements | per submission mode | source and PDF agree |
| Packaging rules | do not apply the camera-ready list | only at final packaging | event decides separate or embedded | all apply |

"No footer" is not the standard. The standard is: no custom header, footer, or page
number, while keeping the slug the style file generates for that stage.

## 3. Fields the Author Kit does not settle

The source states explicitly that the Author Kit has no generic main-text page limit.
These stay `NEEDS_POLICY` until the event's own instructions are read:

- main-text page limit and whether references count
- whether supplementary material or a technical appendix is allowed, and whether it is
  inline after References or a separate file
- whether the reproducibility checklist must be submitted, and embedded or separate
- event-specific archive naming, file-size, deadlines, and submission-site rules
- whether anonymous-review source may be split across files

Do not fill any of these with a usual value.

## 4. Preamble and source rules

Encoded in `scripts/aaai27-format-rules.json` with rule ids:

- `\documentclass[letterpaper]{article}` exactly (`preamble.documentclass`)
- `\usepackage[submission]{aaai2027}` for review; no `submission` for camera-ready;
  `ccby` only with explicit AAAI instructions (`preamble.aaai-style`)
- active required lines: `url` with `hyphens`, `graphicx`, `\urlstyle{rm}`,
  `\def\UrlFont{\rm}`, `natbib` and `caption` with no options, `\frenchspacing`
  (`preamble.required-lines`)
- a `\pdfinfo` block containing only `/TemplateVersion (2027.1)` (`preamble.pdfinfo`)
- forbidden packages (list in the JSON, includes `hyperref`, `geometry`, `float`,
  `multicol`, `setspace`, `times`) (`package.forbidden`)
- forbidden commands that change spacing, layout, fonts, floats, or copyright
  (`command.forbidden`); `\setlength` only for `\tabcolsep` (`command.setlength`)
- no `clip`, `trim`, or `viewport` in `\includegraphics`; crop outside LaTeX
  (`command.graphics-cropping`)
- camera-ready: no `\newpage`, `\clearpage`, `\pagebreak`; anonymous: warn only
- single main `.tex`: no `\input` or `\include` splitting of sections; `.bib` is used
  through `\bibliography{}`, never `\input` (`structure.single-source`,
  `structure.bib-input`)

## 5. Structure and order

- `\maketitle` before one complete abstract; the abstract has no cite-family command
  (`structure.maketitle-abstract`, `abstract.no-citations`)
- optional `links` block between abstract and main body
- order: main sections, optional content appendix, optional unnumbered Ethical
  Statement, optional unnumbered Acknowledgments, References, then only material the
  event allows (`structure.order`)
- three artifacts that are easy to confuse:

| Artifact | Position | Page-limit treatment |
|---|---|---|
| Content appendix | after main content, before Ethical Statement, Acknowledgments, References | part of the main paper, counts toward the limit |
| Supplementary material / technical appendix | after References or a separate file | allowed only if the event says so |
| Reproducibility checklist | before `\end{document}` or compiled separately | event decides; it is neither of the above |

- section numbering optional; numbering to subsection is allowed, subsubsection stays
  unnumbered; a subsubsection existing is not an error

## 6. Citations and references

- in-text `(Author Year)`, no comma between author and year; two authors joined with
  `and`; three authors all listed; four or more use first author plus `et al.`; same
  author and year disambiguated with lowercase letters
- no manual `\bibliographystyle`; the style file selects its own `.bst`
- references may be reduced only to `\small` (9 pt), no smaller
- rendered punctuation and author-count thresholds cannot be inferred from raw
  `\cite` commands, so the script reports `citation.author-count` as `NOT_CHECKED`

## 7. Figures, tables, captions

- figure files `.jpg`, `.png`, `.pdf` only
- bitmaps at least 300 dpi as placed; vector PDFs are checked for font embedding and
  line weight instead of dpi
- text inside figures at least 9 pt; fonts embedded; no Type 3 fonts; lines not
  thinner than 0.5 pt
- table body normally 10 pt, 9 pt if needed, nothing smaller; no `\resizebox` on a
  whole table; `booktabs` is recommended, not required
- ordinary captions below the float, 10 pt roman; algorithm and listing captions are a
  header-style exception; never type `Figure N:` inside `\caption{}`
- information must survive grayscale and common color-vision differences; contrast
  above 4.5:1

## 8. PDF checks

Only a compiled PDF can earn `PASS`: US Letter, two columns, PDF version at least 1.5,
no encryption, no embedded hyperlinks or bookmarks, all fonts embedded and no Type 3,
no page numbers or custom headers or footers, nothing intruding into margins or
column gaps, no unacceptable overfull boxes, and for anonymous copies no identifying
metadata. Generic `Creator: TeX` and `Producer: pdfTeX` fields are not an identity
leak. The script checks header, version, encryption, Type 3 markers, page count, and
the log for errors and overfull boxes; layout, font embedding detail, and figure
quality stay `NOT_CHECKED` for a human or a PDF tool.

## 9. Final package (camera-ready)

At `final-package` stage only: compliant PDF; one main `.tex`; separate `.bib`; only
figures actually used; `.aux` and `.bbl` files the publisher needs; no unused figures,
template notes, review material, or build leftovers; archive at most 10 MB; main
source named after the first author's surname unless the event says otherwise. The
script's `--package` check covers presence of `.bib`, `.pdf`, `.bbl`, `.aux`, a single
main `.tex`, and the size cap.

## 10. Running the script

```bash
python scripts/aaai27_check.py paper.tex --stage anonymous --pdf paper.pdf --log paper.log \
    --technical-appendix unknown --checklist unknown
python scripts/aaai27_check.py paper.tex --stage camera-ready --package final.zip
```

Pass `--page-limit N` only with the number taken from the event's own instructions.
`--technical-appendix` takes `unknown|inline|separate|forbidden`; `--checklist` takes
`unknown|embedded|separate|not-required`. Add `--json` for machine output. Exit code
0 clean, 1 an `ERROR` exists, 2 only `NEEDS_POLICY` or `NOT_CHECKED` remain. Rule ids
in the output map to `scripts/aaai27-format-rules.json`, which also records the
Author Kit file and lines each rule came from.
