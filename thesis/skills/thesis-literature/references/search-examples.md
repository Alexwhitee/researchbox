# 检索示例（search_bib.py）

来自原 bib-search-citation 的三份示例合并而成，内容为英文。论文只用 LaTeX 时 `cite:latex` 即可，Typst 引用片段可忽略。命令在技能目录下运行。

## Example: Compact Query Search

### User Prompt

`Search references.bib for Cheng papers after 2024 on Mamba forecasting and return both LaTeX and Typst citations.`

### Recommended Module

`query`

## Search Mapping

- topic query: `mamba forecasting`
- author filter: `Cheng`
- year filter: `year>=2024`
- inferred field: `has:code`
- citation mode: `cite:both`
- result limit: `5`

### Command

```bash
python scripts/search_bib.py --bib references.bib --query 'mamba forecasting author:Cheng year>=2024 has:code cite:both limit:5'
```

### Expected Output

- JSON `meta.applied_filters` shows the interpreted author, year, and `has` filters.
- Each returned entry includes bibliographic fields and both LaTeX and Typst snippets.
- If there are no matches, the response suggests which filters to relax first.
## Example: Preview Summary

### User Prompt

`Search my Zotero-exported library for photovoltaic forecasting entries, then show me a compact human-readable summary.`

## Recommended Module Sequence

1. `query`
2. `preview`

### Command

```bash
python scripts/search_bib.py --bib references.bib --query 'photovoltaic forecasting cite:both limit:5' > results.json
python scripts/preview_bib_search.py --input results.json
```

### Expected Output

- `search_bib.py` produces the machine-readable JSON source of truth.
- `preview_bib_search.py` renders a short summary without exposing raw BibTeX.
- The final answer keeps exact filtering/scoring claims tied to the JSON payload.
## Example: Raw BibTeX Export

### User Prompt

`Find the best TimeMachine match in references.bib and return one raw entry plus cite snippets.`

### Recommended Module

`query`

## Search Mapping

- topic query: `TimeMachine`
- raw export: `raw:true`
- citation mode: `cite:both`
- result limit: `1`

### Command

```bash
python scripts/search_bib.py --bib references.bib --query 'TimeMachine raw:true cite:both limit:1'
```

### Expected Output

- The top match includes `raw_bib` exactly as parsed from the source file.
- The result includes LaTeX and Typst citation snippets.
- The answer does not rewrite, normalize, or invent missing metadata.
