# Template packs

`assets/templates/` contains synthetic, privacy-safe template presets for common academic formatting scenarios.

The presets are intentionally stored as JSON so they can be reviewed, copied, and adapted without requiring real school or journal documents. They are examples of the rule shape that the formatter and formatter should converge on.

## Included Presets

| File | Use Case | Notes |
| --- | --- | --- |
| `chinese-thesis-basic.json` | Chinese undergraduate or graduate thesis | Includes Chinese abstract, keywords, TOC, figure/table captions, headers, and page-number footers. |
| `journal-article-basic.json` | Journal article submission | Uses tighter margins, Times New Roman English text, required English abstract and keywords. |
| `ieee-conference-basic.json` | IEEE-style conference paper | Provides a compact two-column-oriented rule baseline for future layout support. |

## Status: reference presets, not a CLI input

The CLI reads the format requirement as text (`--format-file` .txt/.docx/.doc) and extracts
rules from it. The JSON presets are examples of the extracted rule shape (and a starting
point when writing a rules file), they are NOT loaded by a CLI flag. To use one from Python,
pass the `rules` object to `paper_format_agent.service.format_paper(paper, out_dir, rules=...)`
with `scripts/` on `sys.path`.

## Contract

Each preset has: `template_id`, `display_name`, `locale`, `scenario`, and `rules`
(formatter-compatible object with `margins_cm`, `body`, `english`, headings, captions,
`header`, `footer`, `required_sections`). `tests/test_templates.py` checks this.
