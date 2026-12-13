---
name: research-idea
description: >-
  Turns the user's materials (project background, results, a draft, a repo, or a vague lead) into a literature-grounded
  scientific question and a falsifiable hypothesis: builds a research map from audited literature, generates candidate
  question-hypothesis pairs, checks claims against prior work, reviews and revises proposals within a budget.
  Also has a quick-evaluation mode that scores one
  finished idea on five dimensions. Use when the user asks for 提出科学问题,
  凝练可证伪假设, 找创新点, 研究想法是否有价值, 查新, 选题, evaluate this idea, score this idea, research idea.
  Also covers 提案返修, 接着上次选题, 换方向, 逐主张查新 and 低成本探针. Not for full experiment plans.
metadata:
  stage: idea
---

# research-idea：从文献证据到科学问题与可证伪假设

## 概述与目标

从用户资料和可审计的文献证据出发建立研究脉络，提出科学问题和可证伪假设，分开判断科学价值、判断可信度和近期投入，给出有界的结论：有可推荐候选、当前范围内无合格候选，或证据不足。候选必须来自前置调查，不得仅凭资料臆造。作者决定做不做；本 skill 只做调查、审问和记录。

## 适用与不适用

- **生成**。从研究方向、现象、DOI、arXiv、题名、PDF 或笔记出发，建立定位后构造候选。
- **返修**。保留作者原稿和备选，先检查稿中实际主张，再决定是否改稿或换题。只要求改行文时交给写作技能。
- **续跑**。从课题的 `PIPELINE.md` 找到上次工作目录，先查 `status`，只补未完成或已失效的判断。
- **快评模式**：用户已有一个成型想法，只想要快速打分与致命缺陷审查（五维框架 Higher、Faster、Stronger、Cheaper、Broader，加想法生命周期与学生能力匹配、范式转移探测、致命缺陷审计，英文评审式结论）：不走下面的完整流程，读 `references/idea-evaluator.md` 照做。完整流程做的是从证据生成并审问候选，可在最后把保留候选交给它做第二意见。

其他需求按交付物分流。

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

为连续课题新建材料时，按 `workflow.py layout-check` 返回的 `paths.ideas` 建立工作记录，按 `artifacts.idea_report` 放置报告。续跑沿用已登记的工作目录。

## 核心流程

完整调查使用 [工作记录与续跑](references/investigation.md)。由宿主读材料、作判断、调用本地脚本。快评跳过工作记录。不要把集成脚本或检索命令交给作者代跑。

1. **锁定范围。** 在课题内建立独立工作目录，记录脱敏目标、资源（具备、明确没有、未知）、作者偏好和已有稿件。用 `init` 开始，在 `PIPELINE.md` 追加该目录的相对位置。
2. **定位。** 用 `literature-search` 的可审计文献池跨分支检索，逐条筛查去重结果。选最多三篇关键种子，双向各追一层。核心论文用 `paper-deep-reader` 的证据卡模式核实原文。按 [研究综合](references/research-synthesis.md) 写 map、稳定 R/O 编号、最近前作、强基线、最简单解释及区分观察。先记 `position`，有关键缺口先补证。
3. **筛选。** 按 [选题视角与论文尺度](references/research-taste.md) 和 [七维价值审问](references/merit-audit.md) 比较候选。生成模式首轮 3–7 项，返修模式从原稿和作者备选开始。用 `pool` 登记 I 编号和可证伪预测。保留资源不变，优先作者备选。
   受管课题在此将候选池交给 `experiment-pipeline` 的 G1。展示证据、最强反例、最小验证和成本。按有效决定优先查新 `selected_idea`，备选以 `park` 保存。报告的 `selected` 是评审保留集合。授权内的自动选择与作者选择使用同一交接标准。
4. **逐主张查新。** 按 [查新](references/novelty-check.md) 核查每个拟保留方向，记录 `decide`。补查限一次。淘汰或暂存后继续处理备选。没有保留方向时可用新证据或新视角重新探索一次，不重复已退出方向。
5. **评审和返修。** 按 [独立审查](references/review-rounds.md) 做价值否决、区分能力和重新选择，默认三轮。科学缺陷可修时用 `revise` 和 `compare`，共享三次实质返修预算。新证据能推翻旧结论，最后一版仍须补审。每步读取返回的 `next`，有依据能推进就继续，直至可交付或有明确阻塞。
6. **交付。** 每个推荐方向写出 [最小辨别实验](references/cheap-probes.md)。按 [报告模板](references/report-template.md) 输出面向作者的 Markdown，运行 `python scripts/check_idea_report.py 报告.md --run-dir 工作目录 --json`。校验记录一致性，学术判断由作者和审查者负责。把结论、缺口、下一步写回课题的 `PIPELINE.md`。
7. **移交。** 只有完整校验通过且 `claim_eligible: true` 的推荐，才可按作者选定的方向交给英文或学位论文链填写待证 Claims 表，再由 `experiment-plan` 起草实验卡。快评分数不能替代查新、评审或实验批准。单独要求探索时只给探针设计，执行另需授权。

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
