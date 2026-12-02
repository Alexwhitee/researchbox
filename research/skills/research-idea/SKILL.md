---
name: research-idea
description: >-
  Turns the user's materials (project background, results, a draft, a repo, or a vague lead) into a literature-grounded
  scientific question and a falsifiable hypothesis: builds a research map from audited literature, generates candidate
  question-hypothesis pairs, runs candidate-level novelty checks and independent review rounds, and ends with a bounded
  verdict (recommended, no qualified candidate, or insufficient evidence). Also has a quick-evaluation mode that scores one
  finished idea on five dimensions. Use when the user asks for 提出科学问题,
  凝练可证伪假设, 找创新点, 研究想法是否有价值, 查新, 选题, evaluate this idea, score this idea, research idea.
  Also covers 低成本探针 for choosing a topic. Not for experiment plans.
metadata:
  stage: idea
---

# research-idea：从文献证据到科学问题与可证伪假设

## 概述与目标

从用户资料和可审计的文献证据出发建立研究脉络，提出科学问题和可证伪假设，分开判断科学价值、判断可信度和近期投入，给出有界的结论：有可推荐候选、当前范围内无合格候选，或证据不足。候选必须来自前置调查，不得仅凭资料臆造。作者决定做不做；本 skill 只做调查、审问和记录。

## 适用与不适用

- 适用：用户有资料或线索，要在文献基础上找科学问题、凝练假设、判断想法值不值得做。
- **快评模式**：用户已有一个成型想法，只想要快速打分与致命缺陷审查（五维框架 Higher、Faster、Stronger、Cheaper、Broader，加想法生命周期与学生能力匹配、范式转移探测、致命缺陷审计，英文评审式结论）：不走下面的完整流程，读 `references/idea-evaluator.md` 照做。完整流程做的是从证据生成并审问候选，可在最后把保留候选交给它做第二意见。
  - 只要检索候选论文：用 `literature-search`。
  - 只要写文献综述正文或做研究缺口综述：用 `literature-review-zh`，按交付语言选择中文综述或英文深度调研。
  - 逐篇精读：用 `paper-deep-reader`。
  - 要完整实验方案、消融矩阵、评测协议：用 `experiment-plan`（或 `experiment-pipeline`）。
  - 不需要文献依据的普通头脑风暴：直接对话即可，不用本 skill。

## 输入与产出

用户要用小实验判断选题时，按 [低成本探针](references/cheap-probes.md) 连接文献缺口、候选探索和正式实验方案。只要求调研或快评时按原流程交付。

- 必需：文本、文件或目录、论文线索、实验现象、仓库或 PR 背景中的至少一种。
- 可选：研究目标、时间与资源边界、审查轮数。
- 产出：一份 Markdown 报告（默认 `docs/ideas/Research-Idea_<主题>_<时间戳>.md`），结构见 `references/report-template.md`。中间材料（检索记录、map、查新判定、审查记录）放在工作目录，不进入正式报告。

## 核心流程

1. **归纳输入。** 摘要目标贡献、服务的问题或决策、资源状态（已具备、明确没有、尚不清楚）。只保存必要且脱敏的内容。提出主题、5–10 个英文关键词、2–5 个核心问题。
2. **文献证据。** 用 `literature-search` 检索并去重，逐条阅读全部候选而不是只看前几条；对入选的核心论文用 `paper-deep-reader` 精读（一篇一个任务，全文优先，只有摘要时收缩结论），记录来源、证据深度、问题、方法、结果、限制和支持或反驳关系。
3. **研究脉络 map。** 按 `references/research-synthesis.md` 写出研究线比较、关键关系和稳定编号的机会点 O、核心论文锚点 R。来源关系与“待验证的综合判断”分开；时间先后、术语相似或测量差异不自动证明继承、因果或矛盾。
4. **生成并筛选候选。** 首轮不预设最佳方向，初始探索 3–7 个候选，最终可保留一个或零个。每个候选写出问题、假设、关键预测、反证、价值与非平凡性、创新或颠覆潜力、最近工作增量、最强替代方向、可信度和投入、脉络依据。定义性假设、无知识增量、方法名代替机制或无意义的场景迁移优先重构或淘汰。全部不合格时，最多用新证据或新解释重新探索一次；资料不足就如实给“证据不足”。
5. **价值审问。** 按 `references/merit-audit.md` 对候选做七维审问，再决定进入审查。
6. **候选级查新。** 对每个拟保留的候选写 5–25 条查询（直接近邻、等价假设、反方证据、适用边界），用 `literature-search` 检索，按 `references/novelty-check.md` 给出判定。决定新颖性的近邻必须读全文；读不到时收缩结论并标注 `evidence_sufficient: false`，不用“没搜到”代替新颖性判断。
7. **独立审查。** 按 `references/review-rounds.md` 做约定轮数的审查（默认 3 轮：价值否决、区分能力、重新选择）。独立性按环境降级并如实写明（全新上下文子代理、同会话分离审查、或交给用户或同行）；自我审查不能写成“多位专家一致认为”。按论证和反例综合，不按多数票。实质改写问题或假设后重新查新。
8. **写报告并校验。** 按 `references/report-template.md` 写报告，运行 `python scripts/check_idea_report.py 报告.md`。脚本只检查结构（frontmatter、各分支必需章节、候选字段、可证伪措辞、引注与书目一一对应、有无泄露工作目录路径），不能判断科学上是否成立。
9. **移交。** 推荐的候选需要实验方案时交给 `experiment-plan`；想要对保留候选做一次快评时，用快评模式（`references/idea-evaluator.md`）。

See: references/research-synthesis.md

## 结论的三种取值

`recommended`、`no_qualified`、`insufficient`。不用加权总分，不用可行性替代价值；一个候选也合法，零候选也合法。`insufficient` 要写明缺什么证据、回到哪一步，不把它包装成“无合格候选”。

## 依赖与降级

- 检索和精读依赖 `literature-search`、`paper-deep-reader`；网络检索不可用时，只能基于用户提供的材料给出 `insufficient` 或带限定的阶段性结论，并如实写明。
- 脚本只用标准库，Python 3.9+。
- 没有可用的独立审查渠道时，`review` 标为 `self-review`，`claim_eligible` 必须为 false。

## 边界

- 不编造论文、数据或结论；未核验的书目标“待核验”并收缩相关论断。
- 结论是对当前检索范围的有界判断，不证明全球空白。
- 工作目录、检索记录路径和内部文件名不得出现在正式报告里。
- 学术诚信：研究想法与最终选题由作者本人负责，AI 产出是调查与审问记录，使用时按所在机构的 AI 使用规定披露。
