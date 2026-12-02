---
name: literature-review-zh
description: >-
  Writes a Chinese literature review or related-work section from an audited candidate pool, scoring papers for
  relevance, planning 3 to 7 sub-topics, drafting argument-style prose with verified citations, and checking structure
  with scripts; also runs a research-gap mode that finds knowledge, method, contradiction, transfer and scale gaps
  across a set of papers, a deep English research report, and a novelty-check mode. Use when the user asks
  for 文献综述, 相关工作, 文献调研, 研究空白, 综述查新, 方向综述汇报, a cross-paper comparison table,
  or importing a DeepXiv evidence cache. For a thesis literature chapter using a local library, use thesis-literature.
metadata:
  stage: literature
---

# literature-review-zh：中文文献综述与研究空白

## 概述

在已检索并去重的候选论文上，完成“评分与选文、子主题规划、论证式写作、结构校验”，或做“研究空白识别”和“综述查新”。综述的论断必须回到所读的证据；读不到全文的地方收缩论断并标明证据深度。作者对最终内容负责。

## 适用与不适用

- 适用：中文综述（期刊相关工作、学位论文文献综述章节、独立综述文章、立项依据）、研究现状梳理、研究空白识别、研究查新。
- 不适用：
  - 检索候选论文、建立可审计的文献池：用 `literature-search`；本 skill 消费它的候选，不再重做检索与去重。
  - 整篇英文综述投稿稿件用 `survey-paper-writer`。
  - 学位论文的参考文献库维护、`\cite` 与 BibTeX 工作流：用 `thesis-literature`。
  - 单篇论文精读：用 `paper-deep-reader`。
  - 把研究空白凝练成可证伪的科学问题与假设：用 `research-idea`。
  - 系统综述的双人盲审筛选与 PRISMA 计数：用 `sr-screener`。
  - 已有综述正文的润色：用 `thesis-polish-zh` 或 `paper-polish`。

## 模式

| 模式 | 何时 | 产出 |
| --- | --- | --- |
| 英文深度调研 | 要多视角检索、反方证据及逐条核验 | 依照 [深度调研模式](references/deep-research/workflow.md) 交付英文调研报告 |
| 方向综述汇报 | 要比较多篇论文并做研究方向 PPT | 按研究问题、方法分类与实验条件生成 [证据比较表](references/deepxiv.md#方向综述与-ppt)，交给 `paper-to-pptx` |
| 计算机研究证据比较 | 要比较算法、模型、系统或工具的实验结果 | 用 [计算机研究证据表](references/cs-comparison.md) 核对版本、实验口径、冲突与证据位置 |
| DeepXiv 导入 | 有检索 JSON 或报告证据缓存 | [导入并核验候选](references/deepxiv.md)，保留来源记录，再选文 |
| 综述（review） | 要一篇综述正文 | 摘要、引言、3–7 个主体主题、讨论、展望、结论 + `.bib` |
| 研究空白（gap） | 要找“还有什么没做、哪里有矛盾” | 空白报告，见 `references/gap-mode.md` |
| 查新（novelty-check） | 要判断某个想法或方向是否已被做过 | 强近邻、反方与边界证据、未确认项、证据深度；不写长篇正文 |

## 核心流程（综述模式）

1. **确认需求。** 主题与核心问题、体裁与读者、语言、篇幅、输出格式、深度档位、可选的风格参考。能从上下文看出的不追问。详见 `references/workflow.md`。
2. **取得候选。** 用 `literature-search` 按 `references/ai_query_generation_prompt.md` 生成 5–25 条查询并检索去重；用户已有题录就直接用。逐条阅读候选，不只看前几条。
3. **评分与选文。** 按 `references/ai_scoring_prompt.md` 由 AI 逐篇读标题与完整摘要，给出相关性分、子主题、理由、抽取字段；相关性不等于证据强度，预印本与正式论文同一尺度。达到门槛且有可用摘要的才进入正式引用集合；证据角色标为直接近邻、支撑、方法、反方、边界。不用低分或无摘要的条目凑篇数，篇数缺口写进工作记录。
4. **规划。** 规划 3–7 个子主题，写出骨架并做一次骨架质量审查（论证式而非清单式）。手动模式在此与用户确认；快速模式跳过确认但不跳过审查。
5. **读到足以支撑论断的深度。** 核心论文读方法与结果；需要逐篇精读时转 `paper-deep-reader`。可用 `scripts/build_evidence_cards.py` 把选中文献整理成证据卡。
6. **写作。** 遵循 `references/expert-review-writing.md` 与 `references/review-tex-section-templates.md`：论证式段落、引用紧跟论点、独立的批判性讨论；正文不叙述本次综述的制作过程（数据库、检索式、数量、筛选），这些放工作记录。LaTeX 骨架与国标样式在 `assets/latex-template/`。
7. **校验。** 运行结构脚本（见下），再用 `citation-checker` 核验 `.bib`、用 `citation-checker` 核对论断与被引文献是否吻合。结构通过不等于论断正确。
8. **交付说明。** 写明证据深度、哪些只读了摘要、哪些没核验、跳过了哪些步骤。

## 脚本（标准库，Python 3.9+，`python scripts/<name>.py --help`）

| 脚本 | 作用 |
| --- | --- |
| `validate_review_tex.py --tex X.tex --bib refs.bib` | 必需章节、`\cite` 键与 `.bib` 一一对应 |
| `validate_subtopic_count.py --tex X.tex` | 主体主题数在 3–7 |
| `validate_no_process_leakage.py X.tex` | 正文里有没有泄露制作过程（数据库、检索日期、纳入篇数等） |
| `validate_citation_distribution.py X.tex` | 引用分布与引用多样性 |
| `validate_counts.py --tex X.tex --min-words N --min-cites M` | 字数与引用数，阈值由命令行给出，0 表示不限 |
| `build_evidence_cards.py --input selected.jsonl --output cards.jsonl` | 选中文献整理成证据卡 |
| `build_reference_bib_from_papers.py --input papers.jsonl --output refs.bib` | 由候选清单生成 `.bib`；生成后仍需核验 |
| `generate_bibtex.py refs.md refs.bib` | 由 Markdown 参考文献生成 `.bib` |

## 依赖与降级

- 脚本只用标准库；编译 PDF 需要本机装有 XeLaTeX（见 `latex-thesis-zh` 与 `latex-toolkit`），没装时只能交 `.tex` 与 `.bib`，并如实说明未编译。
- 没有 `literature-search` 的检索结果时，只用用户提供的题录；不要凭记忆编造文献。
- 没有独立审查渠道时，骨架审查标为自我审查。
- 导出 Word 需要 pandoc 与 `assets/latex-template/` 里的 `.csl`、`.docx`、`.lua`；本 skill 没有包装脚本，需要时让用户或 `latex-toolkit` 按这些资产处理。

## 边界

- 不编造论文、数据或结论；不为凑引用堆砌低相关文献。
- 综述中的“研究空白”只对当前检索范围成立，不证明全球空白。
- 学位论文或期刊投稿使用 AI 辅助时，按所在机构或期刊的规定披露。
- 方法报告（如 PRISMA）只在用户或目标期刊明确要求时才另设，并且不虚构没做过的步骤。

See: references/workflow.md
