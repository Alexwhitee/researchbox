# 无人值守科研问题跟踪与验收

2026-12-13 · [原始审阅](AUTONOMOUS_RESEARCH_AUDIT.md) · [开发计划](AUTONOMOUS_RESEARCH_PLAN.md) · [操作指南](../research/skills/experiment-pipeline/references/server.md)

**放行结论**　目前可做本地验证和受控试点。L2 至 L4 未验收。不能据此承诺只安装 Codex CLI 就能持续完成任意课题。系统可以拒绝超范围操作、记录负结果、暂停并保留缺口。科研问题的价值、数据适用性和实际创新性仍要独立判断。

下表中模块与测试文件分别位于 [experiment-pipeline/scripts](../research/skills/experiment-pipeline/scripts/) 和 [experiment-pipeline/tests](../research/skills/experiment-pipeline/tests/)。标记“离线通过”只覆盖所列回归。

| 原问题 | 已实施的检查 | 对应测试及结果 | 尚待验证或限制 |
|---|---|---|---|
| 01 宿主退出 | workflow_supervisor 的单实例、阶段调用与恢复 | test_supervisor、test_supervised_study 离线通过 | 真实 Codex、SSH 断开、systemd 注销和重启待 L2 |
| 02 完成语义 | workflow 分开记录状态、交付类型、目标达成和剩余工作 | test_operator、test_paper_delivery 离线通过 | 调用侧必须读取 target_met 和实际交付物 |
| 03 过期预留 | workflow_runs 核对领取记录、回执、未知态与已确认未启动任务 | test_operator、test_recovery 离线通过 | GPU 作业身份和失联后的结算待 L3 |
| 04 授权边界 | workflow、workflow_sandbox、run_manifest 约束扩权、输入、输出及运行环境 | test_operator、test_supervisor 离线通过 | 缺少隔离工具即暂停。实际隔离与账单上限待 L2/L3，不能抵御对控制账户的任意写入 |
| 05 实验矩阵 | workflow_matrix 注册必做卡、依赖、条件和分种子覆盖 | test_matrix、test_supervised_study 离线通过 | 一张卡只绑定一个数据集、配置和对照。卡是否足以证明贡献仍需审查 |
| 06 计数 | workflow_statistics 核对唯一单位和逐单位观测，workflow_evidence 核对实际数据集和种子数 | test_scientific_controls 离线拒绝虚增 n 及 n_datasets | 没有可核单位映射的旧汇总路径仍需人工核查 |
| 07 留出集污染 | workflow_runs、workflow_data 比对历轮正式数据摘要和单位集合 | test_matrix、test_data_identity 离线通过 | 更换标识后重复的真实个体仍需数据治理 |
| 08 效应充分性 | workflow_statistics 按单位合并种子并核验预登记效应与区间 | test_scientific_controls 离线区分支持、反向和证据不足 | 自动送审目前仅接受独立有界配对均值，需核准统计假设与比较范围 |
| 09 语义反转 | workflow_claims 数值、方向、全称外推、因果与显著性检查，另有独立 AI 审查 | test_scientific_controls、test_evidence_integrity 离线通过 | 词法检查不能识别所有改写，仍需 L4 抽查 |
| 10 送审质量 | workflow_paper 绑定主稿、来源、可复算图表、PDF、四路意见与复审 | test_paper_delivery、test_supervised_study 离线通过 | 使用编译替身。真实模板、来源权威性、最新要求、排版及审稿质量待 L2/L4 |
| 11 审查独立性 | workflow_iteration 将三轮选题质疑绑定事实、版本与调用，正式目标复核材料来源 | test_iteration 离线通过 | 独立上下文仅代表 AI 模拟审查。真实检索、正文取得与事实核验待 L2/L4 |
| 12 方案否决 | workflow、workflow_iteration 保存原问题、方法尝试、共享限额和候补顺序 | test_iteration、test_idea_workspaces 离线通过 | 真实方法调整是否具有新信息待 L4 |
| 13 资源管理 | workflow_runs、workflow_matrix、监督程序分别限制排队、执行、GPU、截止、调用和恢复输入 | test_matrix、experiment-queue、test_recovery 离线通过 | 只有磁盘余量预检，无硬磁盘配额。按量付费未启用。多 GPU 和训练续跑待 L3 |
| 14 安装 | [安装器](../scripts/install.py) 核对脚本、模板、技能及导入 | [安装回归](../scripts/tests/test_install.py)和干净安装通过 | 部署时仍须在目标主机执行 doctor |
| 15 灾备 | workflow_archive、workflow_state 保存流水、关键状态副本、独立摘要及原路径恢复 | test_archive、test_recovery 离线通过 | 完整文件备份须在无活动授权时调用。Git 工作树另做快照。服务器级断电恢复待验证 |

## L1 本地记录

- 原始提交 `b39d109` 的选定测试 420 项通过。使用 Git 导出复核开发版本 `77b9cfe`，**选定测试 455 项全部通过**。其中 experiment-pipeline 199 项，安装器 5 项，相比基线共增加 35 项。未运行全仓其他无关套件。严格 lint 在 5 包 49 个技能上通过，项目检查保留 4 条警告，与原基线数量一致。
- 干净目录按 `--strict-compat` 安装并用 `--verify` 验证，router、research、paper、thesis、presentation 分别为 1、17、14、8、9 个技能。
- [跨阶段测试](../research/skills/experiment-pipeline/tests/test_supervised_study.py) 逐步重新加载状态，运行真实 Python CPU 子进程和证据检查，分别走到 draft、review_ready。模型产物、审查意见、隔离执行适配器及 PDF 编译使用测试替身。使用合成输入的试验不能计入 L2 至 L4。
- 本机可检测到 Codex 和登录状态。自动送审预检缺少 Linux bubblewrap 和论文编译环境。未向模型、检索平台或外部服务发送真实课题。
- 断网、只读文件系统的本地 Linux aarch64 容器使用 Python 3.13.12 跑通原 CPU 合成场景，并用安装版控制器读取 done/draft。对另一空白课题执行自动送审预检，报告缺少 Codex、TeX 和 bubblewrap，监督程序转 paused，调用次数为 0。未在主机注册任何服务。

从仓库根目录按原审阅范围复跑。各技能测试在自己的工作目录中运行，lint 内部的合同测试不重复计数。以下命令不会注册服务或提交真实科研任务。

```bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTEST_ADDOPTS='-p no:cacheprovider'
D="$(mktemp -d)"
python scripts/install.py --skills-dir "$D/skills" --strict-compat
python scripts/install.py --skills-dir "$D/skills" --verify
python scripts/lint_all.py --strict-sections
for suite in scripts contracts research/skills/experiment-plan research/skills/experiment-run research/skills/experiment-queue research/skills/research-idea research/skills/result-audit research/skills/result-to-claim research/skills/citation-checker paper/skills/integrity-audit paper/skills/paper-pipeline paper/skills/submission-package research/skills/experiment-pipeline; do
echo "$suite"; (cd "$suite" && python -m pytest -q tests)
done
(cd research/skills/research-explore && python tests/test_unattended_campaign.py)
```

## L2 至 L4 上线验收单

以下每级使用独立真实材料，禁止提前提供候选方案、审稿结论、正文或合成的通过回执。可提供获准阅读的真实前作、数据、代码、模板、刊会要求和限制条件。敏感原始数据及服务配置留在获授权的专用主机。

| 级别 | 待执行实验 | 通过所需证据 |
|---|---|---|
| L2 单机 CPU | 从自然语言委托创建新项目。检查真实 Codex 和隔离环境。运行小型课题，断开 SSH、重启监督程序、暂停写入、明确恢复，模拟缺回执、过期和预算耗尽 | 首次委托和预算摘要、doctor、服务日志、状态版本、批次清单、原始输出、真实 PDF 和审查回执。未知作业不重复提交，暂停不自动解除 |
| L3 单机 NVIDIA | 至少 24 小时，分别覆盖多卡并发、资源忙碌、OOM、等待到期、有效与损坏的检查点、主机重启 | 时间线、设备分配、队列记录、任务身份、训练步数与随机状态、费用核对。已完成作业重提为零，未授权扩权为零 |
| L4 真实课题 | 至少 72 小时。覆盖可复现正向、可靠负向、资源不足三种结果，独立人员在干净环境复算并核对引用及投稿要求 | 预登记方案、全矩阵、失败样本、独立复核结论、可编辑稿件、复现差异及容差。关键问题未关闭不得放行，未达到目标必须据实标记 |

验收记录至少包含版本、项目 ID、开始结束时间和时区、环境版本、预期与实测、失败位置、证据文件摘要和复核人。没有实测记录的层级保持未验收。保留控制器、服务和技能版本以便回退，不用模型自述替代运行凭证。
