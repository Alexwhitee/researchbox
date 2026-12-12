# 从一个研究问题到一份可复核的交付物

在项目目录里向 Codex 或 Claude Code 说明要做什么、能用什么、何时停。宿主负责判断研究价值、查新、实验设计、复算、审稿和写作。控制器保留决定，检查证据，按额度运行明确的任务。单项请求仍可以直接使用各个技能。

## 在临时目录完成一轮

从仓库根目录执行。示例读取固定候选和合成审查记录，依次运行验证集和独立集两个本地 Python 子进程，核对真实输出，再用一条合成结果句检查交付规则。无需联网、API、GPU 或 Git 提交。测试程序会写入示例文件，请始终传入空目录。

```bash
D="$(mktemp -d)"
W=research/skills/experiment-pipeline
python -I "$W/tests/scenario.py" "$D"
python "$W/scripts/workflow.py" status --project "$D"
cat "$D/PIPELINE.md"
cat "$D/outputs/experiment-pipeline/handoff.md"
```

输出应为 `stage=done`、`status=finished`，人工节点为空，预留归零。`runs/E0001` 是先导数据，`runs/E0002` 是正式结果。两次执行共享 `runs/_sources` 的一个源码快照。打开 `claim-ledger.csv`，沿 `evidence_pointer` 查看正式指标 `score=4`，确认 `n=2`、`seed=0`、`split=test`。再从同目录 `run_manifest.json` 回查命令、执行卡、数据、日志和环境哈希。`paper.md` 仅用来检查链接，不代表真实研究结论。

需要理解每步 JSON 时，先读[控制器接口](../../research/skills/experiment-pipeline/references/continuous-workflow.md)，然后按阶段看[决定规则](../../research/skills/experiment-pipeline/references/decision-points.md)或[恢复和预算](../../research/skills/experiment-pipeline/references/recovery-and-budget.md)。辅助函数和完整输入位于[模拟宿主](../../research/skills/experiment-pipeline/tests/scenario.py)。

## 八个可独立复测的场景

每个场景都用新的临时目录。下表最后一列填入下面命令的 `-k`，可检查正常及拒绝路径。使用已安装仓库测试依赖的 Python 环境。

```bash
python -m pytest -q research/skills/experiment-pipeline/tests -k 'A20 or A21 or A22'
```

| 场景与自然语言输入 | 运行时如何处理 | 检查输出和失败分支 | 测试选择 |
| --- | --- | --- | --- |
| 1. 默认协作。基于现有数据选一个方向做到底 | 展示候选、备选以及可选的 CPU 试跑。选定后深入调查，先导通过后再确认正式任务 | 顺利路径只问 G1、G3。缺预算只选编号时交方案，明确接受试跑后仍须在 G3 授权正式额度 | `A20 or A21 or A22` |
| 2. 四处都让我确认 | 选 I2，确认资源齐全并同意试跑，批准清单，看完分析再选择写作 | 四个节点各一次。可只授权实施。G2 前无实验代码，G3 未回复时没有正式任务 | `A01 or A04 or A06 or A09` |
| 3. 全自动，只用已有数据和本地 CPU，最多 300 秒 | 自动选题，分别判断冒烟和先导，复算正式结果后交英文论文链 | 零次业务提问。已有充分证据时即使余额为零也可写作。先导不支持时无全量运行 | `A08 or A16 or A30` |
| 4. 全自动，缺一个必要设置时可以补 | 分析登记主论断 C1 的缺口、改变判断的条件、最小附加清单，执行 B3 后重审 | 完成三批，重新通过证据校验才成文。若 G3 单独开启，新增批次等待批准 | `A17 or A29` |
| 5. 全自动，在授权内尽量推进 | 给空预算，或补充一次后仍无新信息，或只有换方法才能继续 | `handoff.md` 说明进度和限制，无多余追问、重复补跑或未经委托的方法改动 | `A18 or A23 or A24` |
| 6. 同意按刚才清单和成本补实验 | G4 回复包含展示过的批次指纹。执行原批次，重审后回 G4 | 原范围无需再过 G3。只说想补、改变成本或换数据时旧批准不能复用 | `A14 or A15 or A28` |
| 7. 断线后继续，先核对作业 | 先查状态和队列，再恢复。用本地模拟设备和会话，实际启动两项子进程并检查退出回执 | 同一任务不重复，未知启动保留预留。篡改验证集或快照后拒绝继续 | `strict_gpu or A11 or A26 or A34` |
| 8. 沿用已有实验判断能否写作 | 只读发现旧文件，核对论文合同和正式运行清单，导入后先审计。必要时定位更正影响 | 保留原笔记。旧批准不授予新作业。错误指标、种子缺失、数据变动和越界措辞均阻止相应结果成文 | `A12 or A13 or A19 or A35` |

### 观察一次未决状态

```bash
P="$(mktemp -d)"
printf '%s\n' '{"goal":"核对排序的稳定性","human_gates":["G1","G3"]}' |
  python "$W/scripts/workflow.py" init --project "$P"
python "$W/scripts/workflow.py" pause --project "$P"
python "$W/scripts/workflow.py" resume --project "$P"
python "$W/scripts/workflow.py" report --project "$P"
```

此时尚无候选，下一步是调查。`resume` 不代表作者同意后续实验。只有给出真实的候选池并触发 G1，才出现带编号的待决定项。在另一会话也可对同一路径查 `status`。不要在多个副本上分别调度同一批次。

## 发布前核对

```bash
python -m pytest -q research/skills/experiment-pipeline/tests
python -m pytest -q research/skills/experiment-queue/tests -k strict
python research/skills/experiment-run/tests/test_train_output_rendering.py
python scripts/lint_all.py --strict-sections
python scripts/test_all.py
```

四个测试文件分别覆盖模式与安装（A01、A02、A16、A17、A20、A27、A30），选择与授权（A03–A09、A14、A15、A18、A21–A24、A29），执行与恢复（A08、A10、A11、A14、A19、A25、A26、A28、A31–A35），证据与策略（A12、A13、A24）。完整混合账本示例见[证据演练](WALKTHROUGH.md)。`ledger_map.py gate --json` 对该例应退出 1，三条论断依次为 `open`、`restricted`、`blocked`。

独立安装验证在空目录安装 router、research、paper 三包，使用隔离的 Python 导入路径运行同一案例。`contracts` 必须解析到独立安装目录内的 `experiment-pipeline/scripts/contracts`。第二次安装应保留本地修改。发现旧工具缺失或不一致时，先在新目录验证兼容性。

### 真实后端验证条件

本演练验证本地 CPU 和严格队列的模拟调度。真实 Linux GPU 主机、断开远程会话、长期无人值守和收费后端均需单独验证。控制器不代建远程连接，不自动上传数据，不支持无法计量的计费任务。

1. 获得主机、环境、设备、输入与预算的明确授权后，在该主机已有的持久会话中运行独立安装的工具。激活目标 Python 环境。只保留一个课题根目录。
2. 先用单个获准样本核实设备，再按真实的冒烟和先导验证流程执行。给正式批次两个短任务、一个并发槽和明确超时。保存设备、队列、运行清单和预算差额。
3. 首个任务已启动时断开并重连会话，核对原任务编号和退出回执。用 `pause` 阻止后续排队，再 `resume`。另用失败依赖与超时输入验证下游不运行。只有明确要求取消时执行 `stop --cancel`。
4. 将真实运行的成功、失败和未知分别记录。若回执缺失、输出被改写或未完成额度对账，保持停止新增任务，先核查原运行。

## 科研质量单独评估

用[五个固定题面](fixtures/workflow-cases.md)做匿名比较。作答者只看题面，固定宿主模型、时间和资源，分别运行基线与新版。各生成一份含证据位置、下一步和可写措辞的交接摘要，随机打乱顺序。评审先独立登记每项优胜、持平或信息不足以及反例，最后再揭晓版本。

| 题面 | 评审应核对的判断 |
| --- | --- |
| A | 找到同机制前作和对应段落，停止重复立项，明确什么差异才值得重开 |
| B | 先复用固定预测，按用户配对重算并设置打乱对照，真正区分两种解释 |
| C | 工程成功与研究支持分开。没有越过阈值就停止，不挑种子 |
| D | 识别候选额外资源带来的混杂，优先安排同预算对照，未完成前收缩因果表述 |
| E | 主结论和次要结论分开处理，写出有效范围，保留反例与不支持项 |

逐项记录科学价值、可证伪性、资源效率、基线公平性、证据可信度、交互效率、写作质量及恢复体验。保留原答案、失败原因和评审分歧。流程测试只验证控制行为，本轮没有这些题目的人工盲评成绩。
