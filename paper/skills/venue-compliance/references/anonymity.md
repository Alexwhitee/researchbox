# Double-blind anonymity procedure

## Table of contents

1. Principle
2. Scan categories
3. Judging a hit
4. Self-citation
5. Links, code, and data
6. Metadata
7. Fix patterns
8. Report shape

## 1. Principle

A reviewer must not be able to infer who wrote the paper or where from the files,
the PDF, or any linked resource. The scanner `scripts/anonymity_scan.py` only finds
candidates; whether a candidate actually reveals identity is a judgment, and the
judgment must not over-flag. A generic related-work citation is not a leak.

## 2. Scan categories

| Category | Look for |
|---|---|
| Names and ids | author names in full and abbreviated form, emails, ORCID, Scholar and DBLP ids |
| Institutions | university, company, lab, group, and project names |
| Local paths | absolute paths from screenshots, logs, or figure sources |
| External links | personal or lab GitHub, homepages, project pages, redirects that expose an organization |
| Self-reference | "our previous work", "we previously proposed", first-person reference to a cited paper |
| Acknowledgments and funding | grant numbers, funder names, named helpers |
| Files and metadata | PDF author and title fields, image EXIF, LaTeX comments with personal notes |
| Content leaks | institution logos in teaser figures, named partner sites in data descriptions, dataset names that point to the lab |
| Language tells | bilingual run-ins such as an English term followed by a Chinese gloss, signature emoji or abbreviations |

The scanner covers the first six categories by pattern. Content leaks and language
tells need a reading pass.

## 3. Judging a hit

For every candidate decide one of: leak (fix), safe (leave), needs author input.
Judge by whether a reviewer could identify the author or institution, not by
whether the string looks personal. State the minimal fix, not a rewrite.

## 4. Self-citation

Keep the prior work in the reference list with complete, accurate metadata and
discuss it in the third person: "Prior work [X] showed", not "our previous work [X]".
Do not rename the cited authors to "Anonymous" unless the venue's own instructions
say to; that rule differs between venues and must come from the profile.

## 5. Links, code, and data

- A link block or code link is allowed only if the venue's instructions allow it, and
  every URL must be identity-safe: no personal or lab account in the path, no
  organization-branded domain, no commit history or profile page that shows the
  author, no redirect that resolves to a personal page.
- Use the anonymous-hosting mechanism the venue recommends, if it names one. A line
  such as "code will be released upon publication" carries no identity and is not a
  violation by itself.
- Open each link yourself, or mark it unverified. Do not assume.

## 6. Metadata

Remove identifying PDF fields (author, a title that names the lab) and image EXIF.
Generic producer fields such as `TeX` and `pdfTeX` are not identity leaks. Check the
compiled PDF, not only the source: a template may emit metadata at build time.

## 7. Fix patterns

| Leak | Minimal fix |
|---|---|
| `Our previous work [3]` | `Prior work [3]` |
| Personal GitHub URL | anonymous mirror or "code will be released upon publication" |
| Lab logo in Figure 1 | remove logo, re-export the figure |
| Grant number in Acknowledgments | omit the section in the review copy; restore at camera-ready |
| a home-directory path visible in a screenshot | re-capture or crop |
| Author field in PDF metadata | clear at export and re-check the output PDF |

## 8. Report shape

```text
Anonymity scan, <venue/stage>, <date>
Candidates: N found by script, M confirmed after reading
Confirmed leaks:   [location | what it reveals | minimal fix]
Needs author input: [location | question]
Judged safe:       [location | why]
Not checked:       [e.g. PDF metadata, no PDF supplied]
```

Source: categories and fix patterns adapted from Great-AAAI-Writing-Skills
`modules/review/04-aaai-double-blind.md` (MIT) and the two-step "flag, then judge"
design in paperjury `references/submission-compliance.md` (MIT).
