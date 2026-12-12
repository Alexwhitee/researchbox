---
name: presentation-pipeline
description: >-
  Routes figure, slide and poster work for a paper, thesis or talk to the one skill that fits,
  covering data plots, TikZ and Draw.io diagrams, AI-drawn schematics, Beamer talks, PPTX
  defense decks and posters, and checks the entry gate. Use when the user asks 怎么做汇报,
  答辩PPT怎么做, 论文配图用什么, 动机图, 方案总览图, 论文图型与叙事, 做海报, 图表或PPT能否一眼看懂, or is unsure which skill applies.
metadata:
  stage: workflow
---

# presentation-pipeline：图表与汇报路由

## Overview

薄路由。判断要产出什么（数据图、示意图、幻灯片、海报），指定一个 skill，查入口条件，在 `PIPELINE.md` 留一行。所有数字、公式、结论必须能追溯到论文或作者的结果；图用作者的数据，不编造。

## When to use

- 用户要做论文配图、汇报或答辩材料，不知道用哪个 skill。
- 用户问“这张图该怎么画 / 用什么工具”。

## When NOT to use

- 已说出具体任务（“把这张图转成可编辑 Draw.io”）：直接用 `drawio-figures`。
- 中文学位论文答辩且手上有 XeLaTeX 论文工程：直接用 `beamer-talk`。
- 不确定该进实验、英文论文、中文学位论文还是图与汇报：用 `research-router`。

## Core procedure

受管课题先核对工作流 `status` 中有效的 `evidence_scope`，随交接材料传递论断 ID、限制和来源。保留限缩条件，将受阻结果放在失败或待验证页，未验证论断只列为问题。范围失效时先重新核验。

1. **判断产出。** 看工作区和请求：有无数据文件、`.tex` 论文、`.pptx` 模板、参考图、学校要求。仍不明确只问一句：“要做的是数据图、示意图、幻灯片，还是海报？手上有数据、论文、模板还是参考图？”
2. **选 skill**，按下表；最多一个主 skill、一个后续。
3. **查入口条件**；缺什么就说，作者明确要求越过时照做并记录。
4. **交接并留痕**：`PIPELINE.md` 追加一行（模板见 `assets/PIPELINE.template.md`）。

## 选择表

| 要做的 | 主 skill | 入口条件 |
|---|---|---|
| 实验结果图、统计图 | `data-plotting` | 作者的数据文件与要论证的结论 |
| 投稿图、多面板图或 R 绘图 | `data-plotting`（期刊图模式） | 数据、待传达的结论与期刊要求 |
| 复刻某论文图的风格（画自己的数据） | `data-plotting`（图片复刻模式） | 参考图与作者的数据 |
| 架构图、流程图（嵌入 LaTeX） | `tikz-figures` | 结构描述 |
| 独立的流程图 SVG 或 PDF（不嵌进 LaTeX 源码） | `drawio-figures`（SVG 流程图模式） | 节点清单或步骤 |
| 技术路线图、汇报配图（可编辑） | `drawio-figures` | 结构描述；已有图片转 drawio 用它的图片重建模式 |
| AI 绘制的示意图，再拆成可编辑 PPTX | `ai-figure-pipeline` | 仓库/论文/参考图；外发服务需作者同意 |
| 要画什么图、图型与叙事 | [技术论文图件设计模式](references/figure-designer/workflow.md) | 论文要论证的点 |
| 学术 Beamer 汇报（会议、开题）；中文学位论文 Beamer 答辩 | `beamer-talk`（单文件模式；XeLaTeX 论文工程用它的学位论文仓库模式） | 论文 PDF/Word/LaTeX，或 XeLaTeX 论文工程 |
| 论文组会汇报与讲稿 | `paper-to-pptx` | 论文或阅读笔记、听众与时长 |
| 多篇论文的方向综述 PPT | `paper-to-pptx`（多论文方向汇报） | 多篇论文或已核验的证据比较表、听众与时长 |
| 要 `.pptx` 的答辩稿 | `defense-pptx` | 论文 PDF/LaTeX 与学校 PPTX 模板 |
| 海报 | `academic-poster` | 论文与图表 |
| 审查现有图、表或 PPT 是否易懂 | [读者检查模式](references/reader-check.md) | 渲染后的成品。有稿件、图注或来源时带上供第二遍核对 |

## 谁来调用

- 英文论文链（`paper-pipeline`）：投稿用图（结果图、方法图），以及论文接收后的会议报告和海报。结果图的数据取自论断账本指向的原始输出，不另行编造。
- 学位论文链（`thesis-pipeline`）：论文插图和答辩材料。

## 答辩稿怎么选

- 要 Beamer 源码：`beamer-talk`。手上是中文学位论文的 XeLaTeX 多章工程，走它的学位论文仓库模式；单篇论文文件（`.tex`、`.docx`、`.pdf`），走单文件模式。
- 必须交 `.pptx`，或学校给了 PowerPoint 模板：`defense-pptx`。

## Output

产出类型、下一个 skill、入口条件结果、作者须提供的一项输入。十行内。

## Boundaries

- 图和幻灯片不凭空补数据；占位内容必须标为占位。
- 外发到图像生成或上传服务，需作者明确同意；默认本地处理。
- 学校和 venue 的模板与格式要求优先。
- 路由器只留日志，不自动推进。
