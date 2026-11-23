---
name: citation-checker
description: >-
  Checks the citations of a paper from its LaTeX source or PDF, or audits a finished BibTeX
  file entry by entry: reference formatting, existence in public scholarly databases
  (verified / needs_review / unverified / check_failed, never silently dropped), per-citation
  topical relevance, and whether review-style sentences are supported by the cited paper. Use
  when the user asks to verify citations, check the bib file, find fake citations, 核查引用,
  检查参考文献, 卷年冲突, DOI 逐字段核对, or whether each \cite matches the cited paper.
metadata:
  stage: citation
---

# citation-checker：从论文正文出发的引用核查

## Overview

直接读 LaTeX 源码（优先）或 PDF，抽出参考文献列表和每处引用的上下文，做四件事：

1. **格式检查**：必填字段、DOI/年份是否合理、格式是否统一（规则见 `references/format-check-rules.md`）。
2. **存在性核查**：到 Crossref、Semantic Scholar、OpenAlex、PubMed、arXiv、dblp 查每条参考文献。命中必须和参考文献的标题（或 DOI）对得上才算存在，否则不算（状态表见下，细则见 `references/verification-statuses.md`）。
3. **逐条相关性判断**：被引文献和本文主题是否相关（由 agent 根据题名、摘要判断，提示词见 `references/thematic-scoring-prompt.md`）。
4. **语义核查**：正文这句话是否真的能由被引文献支持，并区分致命错误（虚假、张冠李戴、矛盾）和只需警告的问题（`references/alignment-check.md`）。

结果是一份报告加一份每条参考文献一个状态的 JSON。所有结论都带证据；查不到、查不了、证据不足就如实写成“未验证”或“无法判断”，不会从报告里消失，也不会被悄悄修正。

本 skill 有两个入口：**正文出发**（本文主流程，不依赖 `.bib`）和 **`.bib` 逐条审计**（`references/reference-verifier.md`：离线整洁检查，再对 Crossref 与 arXiv 做字段级交叉核对，把每条标成 verified、check、fix 或 unverifiable，只提修改建议，不静默改）。

## When to use

- 要核查论文里的参考文献是否真实、格式是否规范、和正文是否吻合，尤其是 AI 辅助写的文献综述或 Related Work。
- 手里是 `.tex` 工程或 PDF，没有（或不信任）整理好的 `.bib`。
- 想知道每个 `\cite` 的那句话有没有被被引文献支持。
- 手里已有一份 `.bib`，要逐条审作者、题名、年份、卷页、DOI、arXiv 号，或投稿前找假引用：走 `.bib` 审计入口，读 `references/reference-verifier.md`。

## When NOT to use

- 想检查论文的论断是否被被引文献或作者自己的实验结果支持（不只是综述句子）：用 `integrity-audit`。
- 要查找文献、建文献池、写综述：用 `literature-search`、`literature-review-zh`；中文学位论文里的文献检索与 BibTeX 整理用 `thesis-literature`。
- 要润色语言：用 `paper-polish`。本 skill 不做润色。

## 前置条件与依赖

需要用多来源追查某条题录的卷年、作者顺序、页码和 DOI 冲突，或准备 Zotero 修订时，读 [题录字段审计](references/reference-metadata-audit/workflow.md)。先输出差异和证据，对照来源并经作者确认后再回写。

- Python 3.9+。在线存在性核查需要 `requests`；读 PDF 需要 `PyMuPDF`（可选）。列在 `requirements.txt`，缺少时脚本会提示安装，不要装进全局 Python，用虚拟环境。
- 在线查询只访问公开、免密钥的学术接口，每次只发题名等少量文本。没有网络时在线检查整体跳过，状态记为 `not_checked`，不能写成“已核实”。
- 脚本不会读取环境变量里的密钥。`--api-key` 会把论文文字发给外部模型服务，只有作者明确要求才使用；skill 用法下不需要它。

## Core procedure

### 1. 解析论文并检查格式

```bash
python scripts/run_citecheck.py <论文目录 | main.tex | paper.pdf> --skip-verification --skip-thematic --skip-semantic -o parsed_report.md
```

目录里有 `.tex` 和 `.bib` 时从 `.bib` 读参考文献，没有 `.bib` 时读 `thebibliography`；PDF 是兜底，解析不如 LaTeX 准确。看一下抽出了多少条参考文献和引用标记，数量明显不对就先告诉作者。

### 2. 存在性核查

```bash
python scripts/run_citecheck.py <同上> --skip-thematic --skip-semantic -o verified_report.md --json citation_status.json
```

| 状态 | 含义 |
|---|---|
| `verified` | 某来源里有标题相似度足够高的论文（或 DOI 相同） |
| `needs_review` | 有相近的论文但不能确定是同一篇，要人工确认 |
| `unverified` | 查过了，最近的命中都不是同一篇；或没有提取到题名所以没有搜索 |
| `check_failed` | 所有来源都出错（断网、限流），什么也没查成；不等于不存在 |

对 `unverified` 和 `needs_review`，可以由 agent 人工补查（出版社页面、DOI 页面、会议论文集），按 `references/verification-statuses.md` 第 4 节记录来源和页面上的原文；补查也对不上就保持 `unverified`，交作者决定保留、替换还是删除。绝不因为“看起来像真的”或“我记得这篇”把它改成 verified。

### 3. 相关性与语义核查（agent 判断）

不要使用脚本里的关键词启发式打分（它们带 `[heuristic]` 标记，不是判断）。由 agent 自己完成：

- 相关性：用 `references/thematic-scoring-prompt.md`，输入本文题名、摘要和被引文献的题名、摘要。
- 语义：对 `.tex` 综述类文本先运行 `scripts/review_alignment/prepare_alignment.py` 生成输入，再按 `references/alignment-check.md` 逐条判定。被引文献只有题名、没有摘要或 PDF 时，结论只能是 `cannot_check`，不打分。

### 4. 报告

汇总表、逐条结果（格式、存在性状态、相关性、语义判定、备注）、问题清单按严重程度排序，并写明：

- 每个来源查到了几条、几条出错、几条没有搜索；
- 判断是 agent 自评，没有独立复核；
- 相关性和语义评分是诊断性的，不代表引用对错的定论。

### 5. 修改文字（可选，须经作者同意）

默认只报告，不改文字。致命错误（`fake_citation`、`wrong_citation`、`contradictory_citation`）经作者逐条或整体同意后，只改“包含该引用的那一句”，其余规则见 `references/alignment-check.md` 第 6 节。

## Output

- 报告（Markdown）和 `citation_status.json`（每条参考文献一个状态）。
- 如做了语义核查：`alignment_input.json` 和逐条判定。
- 如作者同意修改：改动前后的对照。

## Boundaries

- 不编造文献，不补全查不到的元数据，不把“无法验证”写成“已验证”。
- 不静默修正参考文献或正文；任何改动都要作者同意并列出新旧对照。
- 不使用付费接口，不抓取 Google Scholar 或普通网页搜索来“确认存在”。
- 引用核查不是学术不端判定；报告只陈述证据。
- 语义核查最多依据 PDF 前几页或摘要，涉及数值、实验细节的句子只能得出 `cannot_check`。要逐句对照全文、留证据摘录并给出可签字的判定，用 `integrity-audit`。
- 工具和接口随时变化，核查结果注明日期。

See: references/verification-statuses.md
See: references/alignment-check.md
See: references/format-check-rules.md
See: references/api-reference.md
