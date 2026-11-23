# Template and engine

## Table of contents

1. Reading a template
2. Choosing the engine
3. Bibliography backends
4. Keeping the template intact
5. Layout hygiene for overfull boxes

## 1. Reading a template

The venue or publisher template is the contract. Identify, from `--inspect`:

- the document class and its options (for example `[conference]`, `[review]`, `[final]`, `[anonymous]`);
- bundled `.sty`, `.cls`, `.bst` files, which must travel with the source;
- the bibliography style the template names, and whether it expects natbib or biblatex;
- placeholders to replace and instructional comments to delete before delivery.

Keep the template's section order unless the user asks otherwise. Keep abstract,
keywords and references blocks. Replace every placeholder; leave no template
instructions in the delivered file.

## 2. Choosing the engine

| Signal in the source | Engine |
|---|---|
| Plain English, `inputenc`, no font packages | `pdflatex` |
| `fontspec`, `unicode-math`, `ctex`, `xeCJK` | `xelatex` |
| `luatexja`, Lua code, `luacode` | `lualatex` |

The template's own instruction wins over this table. arXiv compiles with
pdfLaTeX unless the source clearly needs another engine, so a paper meant for
arXiv should avoid engine-specific packages when it can.

## 3. Bibliography backends

- `\bibliography{...}` plus `\bibliographystyle{...}`: BibTeX. `latexmk` handles it.
- `\usepackage{biblatex}` plus `\addbibresource{...}`: biber by default, BibTeX only with `backend=bibtex`.
- Mixed signals (biblatex loaded but `\bibliography` also present) are a bug; fix before building.
- Journals that supply a `.bst` expect that style; do not switch styles to make a build pass.

BibTeX hygiene that causes build failures: a `%` comment inside an entry,
unescaped `&` or `_` in a title, a duplicated key, a missing comma between
fields, accented names typed as raw bytes in a file the engine reads as another
encoding. Keys follow one scheme across the file, for example
`firstauthorYEARfirstword`. Whether the entries describe real papers is a
separate job for `citation-checker`.

## 4. Keeping the template intact

- Do not override fonts, margins, `\baselinestretch`, or float parameters to gain space.
- Do not use negative `\vspace` to squeeze figures; venues treat it as a violation.
- Keep paths relative and free of spaces so the project builds on another machine.
- Keep all sources under one project directory; `\input{sections/intro}` rather than absolute paths.

## 5. Layout hygiene for overfull boxes

Fix by cause, not by `\sloppy`:

- Figures: start with `\columnwidth` or `\linewidth`; use a two-column float only when labels need it.
- Tables: set `p{...}` column widths or reduce `\tabcolsep` before reaching for `\resizebox`, which shrinks the font unevenly.
- Equations: break with `split`, `multline`, `aligned`.
- URLs and long identifiers: `\url{}` with the `xurl` or `url` package, or allow breaks with `\allowbreak`.
- A few points of overfull in a paragraph: rephrase one sentence. Do not touch the page setup.
