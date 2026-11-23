# BibTeX 字段约定：标准写法与旧示例的差异

## 目录 (Table of contents)

1. 先读这一条
2. 标准写法对照
3. citekey
4. 摘要放哪里
5. 交给 citation-checker 的检查

## 1. 先读这一条

本技能带来的三份示例文档（[bibtex-types.md](bibtex-types.md)、[conversion-examples.md](conversion-examples.md)、[abbreviation-rules.md](abbreviation-rules.md)）保留了一种“按 GB/T 7714 渲染后的字符串”写法：`author = {Bai J, Zhu W, Liu S, et al.}`、`author = {Li, C., Wang, H., & Zhang, Y.}`、`author = {白朝谷, 李春波, 陆海, 等.}`。

这种写法只适合“给人读、不交给 bibtex/biber 排版”的场合。交给 BibTeX/BibLaTeX 排版时它会出问题：

- BibTeX 只按 `and` 切分作者。逗号分隔的整串会被当成一个姓名，作者数截断、“等 / et al.”、缩写都排不对。
- `et al.`、`&`、`等.` 会被当作字面文字输出。
- 去重与 Crossref/arXiv 核对也无法按作者比对。

**规则**：生成或修改 `.bib` 时一律用下面的标准写法；示例文档里与此冲突的字段写法以本文为准，简称规则、`note` 约定、条目类型选择仍按原文档。

## 2. 标准写法对照

| 字段 | 旧示例写法 | 标准写法 |
|------|-----------|----------|
| 英文作者 | `Bai J, Zhu W, Liu S, et al.` | `Bai, Jie and Zhu, Wei and Liu, Shu and others`（全名不详时可用首字母 `Bai, J.`） |
| 中文作者 | `白朝谷, 李春波, 陆海, 等.` | `白朝谷 and 李春波 and 陆海 and others`（姓名不拆分，不加逗号） |
| 作者很多 | 手写 `et al.` / `等` | 列出全部作者；截断为“等 / et al.”由参考文献样式完成，不手写。只有全部作者确实拿不到时才写 `and others` |
| 机构作者 | `U.S. Department of Agriculture` | `{U.S. Department of Agriculture}`（整体加一层花括号，防止被拆成姓和名） |
| 页码 | `81-84` | `81--84` |
| 标题大小写 | `Gpu-Efficient ...` | 需要保留的大写用花括号保护：`{GPU}-Efficient`、`{BERT}` |
| 语言 | （无） | 中文条目建议显式写 `language = {zh}`，英文写 `language = {en}`。GB/T 7714 样式用它或字符判断来选择“等 / et al.”；以所用样式的文档为准 |
| DOI | `https://doi.org/10.…` | `10.…`（只写 DOI 本体） |
| 文献类型标识 `[J]` `[M]` `[D]` | 出现在渲染串里 | 不写进字段，由样式根据条目类型生成 |

## 3. citekey

简称规则见 [abbreviation-rules.md](abbreviation-rules.md)（英文：作者首字母+年份+关键词；中文：姓氏首字母+年份+简称）。

- 含中文的 citekey 在 XeLaTeX + BibTeX 下通常可用，但在个别链路（旧版 bibtex 排序、Word/Zotero 往返导出、biber 的某些设置）会出错。以实际编译结果为准；一旦报错，改成纯 ASCII key，不要硬撑。
- 一个工程内 citekey 全局唯一；`scripts/dedupe_bibtex.py` 合并多个 `.bib` 时会报告“不同条目复用同一 key”，两条都留着会让 `\cite{}` 指向不确定。
- 已经写进正文的 `\cite{}` key 不要为了好看批量改，除非同时全文替换并重新编译。

## 4. 摘要放哪里

旧约定把摘要写进 `note`（`note = {中文简称: …；摘要: …}`）。这样做的原因是多数参考文献样式不输出 `abstract`，不会污染文末列表。

- 检索侧：`search_bib.py` 的 `abstract:`、`has:abstract` 只认 `abstract` 字段；`note` 里的摘要只能被自由文本检索命中（如 `--query 建模与求解`）。需要按摘要筛选时，把摘要放进 `abstract` 字段。
- 排版侧：若所用样式会输出 `note`，摘要会进入文末参考文献，这时必须放 `abstract`。
- 无论放哪，摘要只能来自文献自带摘要、用户提供的摘要，或你读到原文后的 1～2 句概括；读不到原文就不写，不编造。

## 5. 交给 citation-checker 的检查

整本 `.bib` 写完后用 `citation-checker` 的离线检查（`bibcheck.py`）。与本文相关的告警码：`H-ETAL`（作者里手写了 et al.）、`H-AUTHOR-SEP`（作者像逗号分隔）、`H-PAGES-DASH`（页码单横线）、`H-DOI-FORM`（DOI 带 URL 前缀）、`H-KEY-STYLE`（citekey 风格）、`H-CASE-PROTECT`（大小写未保护）。需要联网核对作者、卷期页、DOI 时用它的在线模式。它只报告问题，改动要你确认。
