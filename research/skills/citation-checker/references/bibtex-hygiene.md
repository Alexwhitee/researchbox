# BibTeX hygiene

## Table of contents

1. Entry types and required fields
2. Citation keys
3. Field formatting
4. Protecting capitalisation and special characters
5. arXiv and preprints
6. What the hygiene pass checks

## 1. Entry types and required fields

| Type | Required | Notes |
|---|---|---|
| `@article` | author, title, journal, year | Add volume, number, pages or article number, doi |
| `@inproceedings` | author, title, booktitle, year | Add pages, publisher or organization, doi or url |
| `@incollection` | author, title, booktitle, publisher, year | Chapters in edited books |
| `@book` | author or editor, title, publisher, year | Add edition and isbn if the style wants it |
| `@phdthesis`, `@mastersthesis` | author, title, school, year | Add type and url |
| `@techreport` | author, title, institution, year | Add number |
| `@misc` | title, year | Use for software, datasets, web pages with `howpublished` or `url` |

BibLaTeX also accepts `journaltitle`, `date`, `@online`; the script treats
them as equivalents.

## 2. Citation keys

- Pattern `firstauthorYEARfirstword`, for example `he2016deep`. Lowercase,
  ASCII, no spaces or punctuation beyond `-`, `_`, `:`.
- One key per work. Two keys for one paper means duplicated numbering and
  divergent metadata.
- Keys are stable once cited. Renaming requires updating every `\cite`.
- Keys are compared case-insensitively by BibTeX styles on some systems;
  never rely on case to tell two keys apart.

## 3. Field formatting

- Authors: `Last, First and Last, First`. Use `and others` to truncate; the
  literal string `et al.` renders wrongly. Separate with `and`, never commas
  or semicolons.
- Corporate author: wrap in braces, `{World Health Organization}`.
- Pages: `123--145` with a double hyphen. Use `number` or the article number
  field for article-numbered journals, not `pages` ranges that are invented.
- `doi`: the bare DOI, `10.1109/CVPR.2016.90`. No `https://doi.org/` prefix
  inside the field; if you want a link, add a separate `url`.
- Months: three-letter macros, `jan`, `feb`. Prefer omitting months unless the
  style prints them.
- Year: four digits. Use `year = {2024}`. A suffix letter (`2024a`) belongs
  in the style, not the field.
- Journal names: be consistent. Either all full names or all standard
  abbreviations, following the venue's style.
- Do not put a `%` comment line inside an entry; BibTeX reads it as part of
  the field. Full-line comments between entries are fine.

## 4. Protecting capitalisation and special characters

- Styles that lowercase titles will damage acronyms and proper nouns. Brace
  them: `{BERT}`, `{GPT}-style`, `{ImageNet}`, `{L}ipschitz`.
- Protect the whole title only when the venue wants it kept verbatim:
  `title = {{Attention Is All You Need}}`.
- Escape `&`, `%`, `_`, `#` in text fields: `\&`, `\%`, `\_`, `\#`. URLs are
  the exception when `url` or `\url` is used.
- Accents: `Garc{\'i}a`, `Fran{\c{c}}ois`, `Gr{\"o}bner`, or UTF-8 when the
  toolchain is biber or modern bibtex8 with `inputenc`. Pick one convention
  per file.
- Math in titles stays in `$...$`.

## 5. arXiv and preprints

Preferred entry for an arXiv-only paper:

```bibtex
@article{vaswani2017attention,
  author        = {Vaswani, Ashish and Shazeer, Noam and others},
  title         = {Attention Is All You Need},
  journal       = {arXiv preprint arXiv:1706.03762},
  year          = {2017},
  eprint        = {1706.03762},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL}
}
```

- `eprint` and `archivePrefix` make the id machine-checkable even when
  `journal` carries the display text.
- When a published version exists, cite it instead and drop the arXiv fields,
  unless the argument depends on the preprint version.
- Keep the version suffix (`v2`) only when citing a specific version.

## 6. What the hygiene pass checks

Missing required fields, placeholder values (`TBD`, `?`), non-four-digit or
out-of-range years, DOI format and prefix form, arXiv id format, `et al.` and
comma-separated authors, single-hyphen page ranges, `%` lines in entries,
duplicate keys, duplicate DOIs, duplicate normalised titles, acronyms that may
be lowercased, arXiv recorded as a journal without `eprint`, unusual key
characters, and, with `--tex`, keys cited but missing and entries never cited.
It does not check venue-specific style (numbering, abbreviation list, `.bst`
details); see `venue-compliance`.
