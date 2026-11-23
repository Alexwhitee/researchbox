# 非 Zotero 与混合管线（书目与引用）

默认示例以 **Zotero + BibTeX + LaTeX** 为主；若你使用 **EndNote、Mendeley、NoteExpress** 或 **纯 Word**，可参考下列路径。

约定：下文的“参考文献目录”指你论文工程里放 `.bib` 的位置（常见为 `论文章节/references/`），以你实际目录为准。

## EndNote / Mendeley / NoteExpress

- **与 LaTeX 协作**：在软件中将条目导出为 **BibTeX**（或先导出 RIS，再用 Zotero/JabRef 转为 `.bib`），放入参考文献目录并在主 TeX 中 `\bibliography{...}` 引用。
- **去重**：各软件自带去重；合并多源题录后，导出前后各运行一次 `scripts/dedupe_bibtex.py`，并读它列出的每一条被丢弃记录。
- **citekey 规则**：导出 BibTeX 时注意 citekey 是否与 [abbreviation-rules.md](abbreviation-rules.md) 的简称规则一致；不一致时以你论文中 `\cite{}` 实际使用的 key 为准，批量替换或统一在 `.bib` 中改 key。
- 导出后的 `.bib` 常见问题（作者写成 `et al.`、逗号分隔作者、页码用单横线）见 [bibtex-conventions.md](bibtex-conventions.md)，整本核查交给 `citation-checker`。

## 纯 Word（无 LaTeX）

- 使用 Word **引用与书目**功能或 EndNote 插件生成参考文献表，**不替代** Word 自带引用引擎；Word 成稿的版式与格式修复交给 `paper-format-agent`。
- 若后期需改投 LaTeX 模板：通常需将参考文献表**导出为纯文本**或从管理器再导出 BibTeX，由本技能「生成 BibTeX」模式清洗字段。

## 分工

| 环节 | 建议 |
|------|------|
| 题录批量管理 | 仍以专业文献管理软件为主 |
| 综述段落、`\cite` 润色、从列表生成 Bib | 使用 `thesis-literature` 各模式 |
| PDF 全文抽取 | 使用当前环境里的 PDF 读取工具；抽不到正文时不要编造摘要 |
| Word 成稿格式 | 使用 `paper-format-agent` |
| 整本 `.bib` 与 Crossref/arXiv 核对 | 使用 `citation-checker` |

## 注意

- 不保存任何数据库账号密码；导出与 API 密钥仅保存在本机环境变量或软件配置中。
