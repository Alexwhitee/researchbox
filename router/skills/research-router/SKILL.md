---
name: research-router
description: >-
  Thin top-level router for the research skill collection: decides whether a request belongs to the
  experiment evidence chain, the English paper chain, the Chinese thesis chain or the figure and
  presentation layer, checks that the two hand-off files (the paper contract and the claim ledger)
  exist where the next step needs them, and names the one pipeline skill to enter. Use when the user
  asks 我现在该进哪条链, 科研流程怎么走, 从哪里开始, 实验和论文怎么衔接, or is unsure which research skill applies.
metadata:
  stage: workflow
---

# research-router

## Overview

薄路由，只回答一个问题：现在该进哪条链。它不执行任何阶段，也不含阶段逻辑；进入某条链之后，由那条链自己的 pipeline 继续路由。

科研 skill 分成四块：

- **实验证据链 E**：规划实验、运行、审计结果、判定结果能支撑什么论断。与写作语言无关。
- **英文论文链 P**：想法、论文合同、写作、回查、审稿、投稿、rebuttal。
- **中文学位论文链 T**：选题、章节、写作与润色、格式、评审、评阅意见回复、答辩。
- **图与汇报层 F**：图、幻灯片、海报，被 P 和 T 按需调用。

链与链之间只通过两样东西交接：**论文合同**（待证论断清单 C1..Cn）和**论断账本**（每个 Cn 的证据判定）。

## When to use

- 用户不知道从哪里开始，或在英文论文、中文学位论文、实验之间不确定。
- 用户换链：实验做完要写论文，论文接收后要做报告。
- 用户问实验结果能不能写进稿件，不清楚该先做什么。

## When NOT to use

- 用户已说出具体任务（“训练挂了 CUDA OOM”“做答辩 PPT”）：直接用对应 skill，不加路由步骤。
- 已经在某条链里，问下一步：用那条链的入口，`experiment-pipeline`、`paper-pipeline`、`thesis-pipeline` 或 `presentation-pipeline`。

## Core procedure

1. **判断要做什么。** 先看工作区能回答什么：有无论文合同（`PAPER_CONTRACT.md`）、实验卡（`experiment_cards.json`）、论断账本（`claim-ledger.csv`）、`.tex` 工程（英文 venue 模板，还是中文学校模板）、评阅意见或审稿意见。仍不明确，只问一句：“要做的是实验、英文论文、中文学位论文，还是图和汇报？”
2. **选链**，按下表，只指定一个入口。
3. **查交接物。**
   - 写任何一章的**结果**之前：要有通过 `claim_ledger.py validate` 的论断账本。没有，先进实验链；作者明确要越过，照做并记录。背景、方法、综述这类不报告新结果的部分不必等它。
   - 规划实验之前：要有论文合同的论断表（编号 C1、C2）。没有，先去所属写作链的选题或规划阶段产出合同，再回来。
4. **留痕。** 在 `PIPELINE.md` 追加一行（模板见 `assets/PIPELINE.template.md`）。

| 用户要做的 | 进哪条链 | 入口 skill |
|---|---|---|
| 规划、运行、审计实验，判定结果支撑什么论断，复现论文 | 实验证据链 E | `experiment-pipeline` |
| 继续已有科研项目、查看课题进度、做本课题组会交接 | 实验证据链 E | `experiment-pipeline` 的续接与交接模式 |
| 英文会议或期刊论文：想法、写作、审稿、投稿、rebuttal | 英文论文链 P | `paper-pipeline` |
| 中文学位论文：结构、写作、格式、评审、评阅意见回复、答辩 | 中文学位论文链 T | `thesis-pipeline` |
| 图、幻灯片、海报 | 图与汇报层 F | `presentation-pipeline` |

同一个人同时写英文论文和中文学位论文很常见：两条写作链各走各的，互不路由；它们共用同一条实验证据链，共享同一份论断账本。

## 链间交接

**论文合同。** 一张 Claims 表，列为 `id`、`statement`、`primary`、`minimum_convincing_evidence`、`anti_claim`、`where`。编号 `C1`、`C2`，不补零。写作链在选题或规划阶段填写，实验链据此规划实验。

**论断账本。** 由 `result-to-claim` 产出，每个研究论断一行，判定为 `yes`、`partial`、`no`。写作链只读，不改判定。稿件里关于结果的句子不得强于对应论断的判定：

| 账本判定 | 稿件可以怎么写 |
|---|---|
| `yes` | 写成成立 |
| `partial` | 只用账本 `revision` 栏给出的更窄说法 |
| `no`，或完整性状态为 `fail` | 不得写成结果 |

稿件句子的编号（`integrity-audit` 自动生成的 `C001`、`C002`）与研究论断编号（`C1`、`C2`）是两个编号空间，用一张两列的链接表对应，不混用。完整规则与校验脚本在仓库的 `contracts/`，不随本 skill 分发。

## Output

进入的链、入口 skill、交接物检查结果、作者必须提供的一项输入。控制在十行内。

## Boundaries

- 只路由，不执行任何阶段，不自动推进；阶段是否完成由作者确认。
- 不编造数据、引用、结果或审稿意见；模拟评审的分数只是诊断，不是对录用、盲审或答辩的预测。
- 两条写作链互不路由；英文论文走 `paper-pipeline`，中文学位论文走 `thesis-pipeline`。
- 不判定论断是否成立：那是实验链里 `result-to-claim` 与作者的事。
- 路由器只留日志，不保存状态机。
