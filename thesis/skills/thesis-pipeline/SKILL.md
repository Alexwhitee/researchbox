---
name: thesis-pipeline
description: >-
  Routes a Chinese master's or doctoral thesis project through its lifecycle, from
  literature and chapter structure to format, build, review, review-response and
  defense, by detecting the stage, naming the one skill that fits and checking the
  entry gate. Use when the user asks 论文怎么推进, 下一步做什么, 学位论文全流程,
  毕业论文该用哪个技能, 从哪里开始, or is unsure which thesis skill applies.
metadata:
  stage: workflow
---

# thesis-pipeline：学位论文流程路由

## Overview

薄路由，不写论文内容。它判断论文处在哪个阶段，指定下一个该用的 skill，检查入口条件，并把决定记到 `PIPELINE.md`。论文由作者本人写；各 skill 做的是结构梳理、审查、格式和构建，不替作者生成论文，也不用来规避查重或 AI 检测。

## When to use

- 用户有一个学位论文项目但不知道该用哪个 skill。
- 用户问“下一步做什么”“整体怎么推进”。
- 用户换阶段（初稿完成、收到评阅意见、要答辩）需要交接。

## When NOT to use

- 用户已经说出具体任务（“XeLaTeX 编译失败”“做答辩 PPT”）：直接用对应 skill，不加路由步骤。
- 用户要写的是期刊/会议英文论文：转 `paper-pipeline`。
- 用户要做的是实验本身（规划、运行、审计、判定论断）：转 `experiment-pipeline`。
- 不确定该进实验、英文论文、中文学位论文还是图与汇报：用 `research-router`。

## Core procedure

受管课题进入写作时，先用工作流 `check` 核对 `{"action":"write"}`。按当前有效的 `evidence_scope` 和 `writable` 安排章节论证与作者原稿修订，保留限缩措辞、反例和来源。受阻结果只列为局限，未验证论断只列为问题。范围失效时先重新审计。

受管课题在 G1 选定且审查合格后只填论文合同，方向可由作者选择或按委托选定。G4 进入写作时按证据范围交付章节论证安排、证据和对已有作者稿的修改建议。已有决定不重复询问。任何跳步均不能越过证据与资源限制。

1. **判断阶段。** 先看工作区能回答什么：有无 `.tex` 工程、`.docx`、`.bib`、评阅意见、学校格式规范。仍不明确时只问一句：“手上有什么：选题和文献、章节草稿、完整初稿、评阅意见，还是答辩材料？”
2. **选 skill。** 按下表指定一个主 skill，最多一个后续 skill。
3. **查入口条件。** 条件不满足就说出缺什么、哪个 skill 能产出；作者明确要求越过时照做并记录。
4. **交接。** 说明所选 skill 需要用户提供什么，然后运行它。
5. **留痕。** 每个决定在 `PIPELINE.md` 追加一行：阶段、所选 skill、入口结果、是否越过。模板见 `assets/PIPELINE.template.md`。

## 阶段表

| 阶段 | 主 skill | 入口条件 |
|---|---|---|
| 选题与研究设计 | `research-idea`（有文献支撑的科学问题与可证伪假设）；待证论断落进论文合同的论断表，章节写在 `where` 列 | 一段话的选题描述 |
| 开题报告、研究计划或申请书 | `research-proposal` | 选题、已有证据和学校或项目要求 |
| 文献与综述 | `thesis-literature`（作者本地库、`\cite{}`、BibTeX）；联网检索 `literature-search`；用文献池写综述 `literature-review-zh`；系统综述筛选 `sr-screener` | 研究主题或已有题录 |
| 实验与证据 | `experiment-pipeline`（实验链，产出论断账本）；统计报告审计 `stats-audit` | 论文合同的论断表 |
| 章节结构与逻辑 | `thesis-polish-zh`（整章结构模式） | 作者写的章节草稿 |
| 语言润色与去模板化 | Markdown 或粘贴文本用 `thesis-polish-zh`；`.tex` 工程内用 `latex-thesis-zh`；英文或含大量 LaTeX 公式时润色前后用 `paper-polish` 锁定数字与引用 | 作者写的正文 |
| 公式与符号 | `thesis-polish-zh` | 含公式的章节 |
| 图表与插图描述 | `drawio-figures`、`thesis-polish-zh`；图型与叙事设计用 `presentation-pipeline`（图件设计模式）；数据图与其他图的选择见 `presentation-pipeline` | 图的内容与数据由作者提供 |
| 引用核验 | `citation-checker`（题名查存在、相关性）；`latex-thesis-zh` 的参考文献模块（GB/T 7714 与 DOI 元数据）；整本 `.bib` 字段核对 `citation-checker` | `.tex`、`.bib` 或参考文献列表 |
| 论断对账 | `thesis-reviewer`（按论断账本核对论文写法不强于判定）；正文论断对被引文献用 `integrity-audit` | 论断账本与正文 |
| LaTeX 格式与编译 | `latex-thesis-zh` | 学校模板与 `.tex` 工程 |
| Word 格式 | `paper-format-agent` 检查现有 Word，`manuscript-to-word` 从 Markdown 生成 Word | 稿件与目标版式 |
| 终审与盲审前自查 | `thesis-reviewer`，格式终检配合 `latex-thesis-zh` | 完整初稿 |
| 评阅意见回复 | `latex-thesis-zh`（评阅意见回复模块） | 评阅意见原文 |
| 答辩材料 | `beamer-talk`（Beamer/Typst）；要 `.pptx` 用 `defense-pptx`；海报 `academic-poster`；总体选择见 `presentation-pipeline` | 定稿论文 |

## 与其他链的关系

从 `research-idea` 正式移交时，核实作者选定的方向、完整报告与工作记录校验、recommended 和 claim_eligible 为 true。快评只供讨论。论文合同按 `id | statement | primary | minimum_convincing_evidence | anti_claim | where` 填表。I 编号留在选题记录，C 编号按待证论断独立分配。把最强替代解释和正式验证要求交给实验链，在 where 标注章节。低成本探针不能直接写成学位论文结果。

学位论文链自己决定阶段和顺序，不经过 `paper-pipeline`。实验由实验链完成并交出论断账本；图、幻灯片、海报的制作工具来自汇报层。
论文链的 skill 只当作与语言无关的工具使用：`citation-checker`、`stats-audit`、`integrity-audit`、`paper-polish`、`presentation-pipeline`（图件设计模式）、`sr-screener`。
它们的正文是英文，处理的内容语言跟随用户材料，用前确认它能处理中文文本。要写的是期刊或会议英文论文时，转 `paper-pipeline`。

See: references/stage-gates.md

## 典型顺序

- 从零到初稿：选题 → 文献 → 实验与证据 → 结构 → 逐章写作与润色 → 公式与图表 → 引用核验。
- 交稿前：引用核验 → 论断对账 → 格式与编译 → 终审自查 → 学校规范终检。
- 评阅后：评阅意见回复 → 针对性修改 → 复审 → 格式终检。
- 答辩前：定稿 → 答辩材料 → 提问准备。

## Output

检测到的阶段、下一个 skill、入口条件结果、用户必须提供的一项输入。控制在十行内。

## Boundaries

- 不替作者撰写论文正文，不调整文本以规避查重或 AI 检测；检测类脚本只用于自查。
- 阶段是否完成由作者确认，路由器不自动推进。
- 学校规范优先于任何 skill 的默认规则。
- 不把模拟评审的结论当作真实盲审或答辩的预测。
