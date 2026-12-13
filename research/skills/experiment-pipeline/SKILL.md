---
name: experiment-pipeline
description: >-
  Coordinates an ongoing research project with optional decisions, bounded runs and evidence checks.
  Use when the user requests 完整课题, 全自动科研, 接着做科研, 实验流程, 下一步做什么实验, 科研简报 or 组会进展交接.
metadata:
  stage: workflow
---

# experiment-pipeline：实验流程路由

## Overview

咨询和单项任务按下表路由。用户明确要求推进完整课题或续跑受管课题时，宿主按[连续科研流程](references/continuous-workflow.md)一次完成一个获准动作。只在启用且没有有效决定的节点等作者。

用户授权按 idea 隔离实验时，在作用域记录 `worktree:true`。进入实施后先运行 `workflow.py workspace`，再到返回的工作区改代码和配置。

## When to use

- 继续已有课题、生成科研简报、准备组会交接：用下方续接模式。
- 用户要做硕士论文/论文的实验部分，不确定先做什么、该用哪个 skill。
- 用户换步骤（计划做完要运行、运行完要判断结论、要投稿前查证据缺口）。

## When NOT to use

- 用户已说出具体任务（“复现这个仓库”“训练挂了 CUDA OOM”）：直接用对应 skill（`paper-reproduction`、`safe-debug`）。
- 要决定选题或判断 idea 值不值得做：用 `research-idea`。
- 英文论文写作：`paper-pipeline`；中文学位论文写作：`thesis-pipeline`；统计报告规范：`stats-audit`。
- 不确定该进实验、英文论文、中文学位论文还是图与汇报：用 `research-router`。

## Core procedure

只处理明确委托的范围。受管课题临时单项、模式切换和版本升级见[服务器运行指南](references/server.md)。未受管单项直接交对应技能。

有计算额度的完整服务器委托先核对 `status.next`。按 `baseline`、`synthesis`、`pool` 分步提交基线定位、综述证据、候选优先级。宿主直接管理新实验课题时在 `init` 加 `baseline_first:true`。具体字段见[连续科研流程](references/continuous-workflow.md)。仅在开发集调整方案，独立集用于最终检验。

新课题先用 `python scripts/workflow.py layout-init --project <课题根目录>` 初始化目录。旧课题用 `python scripts/workflow.py layout-check --project <课题根目录>` 核对路径并按需登记。默认位置和接入方式见[科研课题目录与命名](references/project-layout.md)。

先区分请求范围。完整课题用 `python scripts/workflow.py status --project <课题根目录>`，从当前技能目录调用。新课题默认只问选题 G1、全量 G3。明确四处确认时加资源 G2、结果 G4。全自动没有人工节点。每处的提问和自动判断见[决策规则](references/decision-points.md)。有受管记录时，直接点名执行技能也须遵守同一决定。下列路由步骤适用于普通咨询。

1. **判断环境。** A：调用 API 评测、检索召回、规则/统计方法、小模型、数据分析。B：训练或微调、大规模推理、多 seed 长任务、需排队的 sweep。两者都有时先 A 做小规模验证，再 B 跑正式实验。
2. **判断步骤。** 看工作区：有无实验计划/实验卡、运行日志、结果文件、claim 清单。仍不明确只问一句：“现在是：还没计划、已有计划待运行、已有结果待审计，还是要判断结论？”
3. **选 skill**，按下表。最多一个主 skill、一个后续。
4. **查入口条件**，不满足就说缺什么、哪个 skill 能产出。不得越过实验授权、预算或证据条件。
5. **交接并留痕**：在 `PIPELINE.md` 追加一行（模板见 `assets/PIPELINE.template.md`）。

## 续接与交接模式

用户说「接着做」「生成简报」「准备组会」时，按 [续接与交接](references/research-handoff.md) 读取项目记录并定位下一步，或生成有证据链接的 Markdown。只有用户要求制作幻灯片时才交给 `paper-to-pptx`。

## 步骤表

| 步骤 | A 本地无 GPU | B 服务器 GPU | 入口条件 |
|---|---|---|---|
| 获取论文全文 | `literature-download` | 同左 | DOI、题名或出版社链接 |
| 复现基线 | `paper-reproduction` | `paper-reproduction`，再 `experiment-run` | 论文或仓库地址 |
| 规划实验 | `experiment-plan` | `experiment-plan` | 论文合同的论断表（C1..Cn），或 claim 清单、研究方案 |
| 小规模探索 | `research-explore`（需作者明确授权） | 同左 | 已选定任务、数据、评测 |
| 搭环境、固定种子 | `experiment-run`（可复现环境模式） | 同左 | 已批准的实验卡 |
| 执行 | `experiment-run` | `experiment-run`（训练启动用它的训练模式） | 已批准的实验卡 |
| 多配置排队与监控 | 不需要 | `experiment-queue` | SSH 与服务器配置由作者自备 |
| 运行异常或指标不可信 | `safe-debug`（故障或异常结果模式） | 同左 | 报错或异常指标 |
| 结果审计 | `result-audit` | `result-audit` | 原始日志与指标 |
| 声称前检查 | `result-audit`（声称前闸门） | 同左 | 要写进正文的结论 |
| 判断结论与补消融 | `result-to-claim` | 同左 | 通过审计的结果 |
| 统计报告 | `stats-audit` | 同左 | 结果表与实验协议 |
| 投稿前证据缺口 | `experiment-plan`（目标 venue 证据缺口模式） | 同左 | 目标 venue 与现有证据 |
| 交接写作 | `paper-pipeline`（英文论文）或 `thesis-pipeline`（中文学位论文） | 同左 | 通过 `claim_ledger.py validate` 的论断账本；写作链只读，不改判定 |

See: references/combos.md

## Output

咨询在十行内给出下一步。连续推进时回显当前目标、确认点和预算，交付该阶段实际成果及原始证据链接。恢复、暂停或变更读[恢复与预算](references/recovery-and-budget.md)。

## Boundaries

- 先规划后运行；声称前必须重跑并读原始输出；异常先查原因再调参；结论分级；记录命令、commit、seed、配置、环境。
- 长任务、远程任务、付费调用、覆盖或删除数据，都先说清命令、成本和停止条件并得到作者同意。
- 本集合没有覆盖 RAG、Agent Memory 方向的评测协议（检索器对比、记忆机制消融、基线选择需要作者自己设计，可用 `experiment-plan` 起草）。
- 连续模式接受边界明确的启动委托和对具体补跑批次的明确批准。宿主权限独立生效。全自动无法继续时先完成获准工作再交报告。不得提交论文。

明确委托服务器长期科研且 Codex 为固定费用时，按[服务器指南](references/server.md)整理委托，用 start 登记一次，用 supervise 驱动后续步骤。普通单项、default 和 manual 不启动服务。
