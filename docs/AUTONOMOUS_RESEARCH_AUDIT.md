# ResearchBox 在 Codex CLI 服务器上的无人值守科研能力审阅

2026-12-13 · 审阅基线 `f37c42e02bd8` 加当时工作区的 20 个已修改文件和 11 个未跟踪文件 · 仅审阅，未改运行逻辑

[能力分工](#flow) · [必须解决](#blockers) · [扩展前补齐](#gaps) · [实施顺序](#roadmap) · [上线验收](#acceptance) · [验证与复跑](#reproduce)

## 上线结论

**暂不建议把整项课题交给服务器后长期离线等待论文。** ResearchBox 能让活跃的 Codex 会话按预算组织实验、核验部分证据，证据充分时交付本地初稿。当前版本缺少会话结束后的自动接管机制，也无法仅凭完成状态证明必要实验已跑齐、结论正确、稿件达到目标会议或期刊的要求。

按一名研究者、一台 Linux 服务器、一个权威课题目录、连续数天、多批次和多种子评估。假定作者启动时已提供方向、论文目标、合法可用的数据和算力，并允许在明确上限内自主行动。重点是可通过程序运行的实证研究和英文论文。这里的“所有实验”指支撑目标主张所必需的验证、基线、主实验与适用的消融和稳健性检查。预先约定的科学停止条件仍应生效。

| 你希望做到的事 | 当前判断 | 实际边界 |
|---|---|---|
| 一次输入目标和资源，之后不再选择或批准 | 有条件可用 | `mode=auto` 可关闭四个业务确认点。宿主仍需调查、形成协议、生成代码和事件，独立审查和运行授权须真实可用 |
| 断开 SSH、Codex 退出甚至机器重启，课题持续推进 | 未达到 | 活着的执行进程可继续当前工作。没有跨阶段监督程序在宿主退出后重启、对账、审计并写稿 |
| 运行整个必做实验矩阵，失败后自动修复、换方案 | 部分可用 | 可运行明确的受管批次，有修复和候补机制。没有覆盖全部必做项的自动执行与结案检查 |
| 分析结果并给出可追溯的论文初稿 | 有条件可用 | 正式证据、账本、稿件链接等有实质校验。主张不足、资源不足或试跑失败时也可以报告结束 |
| 自动交出经独立复核、满足目标刊会要求的高质量论文 | 未达到 | 真实引用支持、统计充分性、定性表述、贡献价值和完整交付包都缺少统一的强制验收。项目明确不代投 |

**最有判别力的三个实测结果**

1. 受管 CPU 批次第一项成功，第二项在暂停期间过期。两轮 `resume → dispatch` 后仍是 `running`，第二项一直 `pending`，预留未释放。
2. 合成计划里有四张 P0 卡，只运行两张就能交稿。另一个试验把有两条 ID 的数据报告成 `n=20000`，账本填写 `n_datasets=99`，仍进入 `write`。
3. 原始指标从 1 升至 4。给账本中的开放论断链接一句方向相反的 `R decreases score`，并沿用模拟宿主的“已支持”判定，流程返回 `finished/done`。

这些是刻意构造的边界输入，说明检查能漏掉哪些错误。它们不能用来估计真实 Codex 会话出错的概率。

<a id="flow"></a>

## 1. 从一句委托到交稿，谁在推进

| 阶段 | 项目已经实现 | 仍需宿主或外部环境完成 |
|---|---|---|
| 接收委托 | [总路由](../router/skills/research-router/SKILL.md#L36-L45) 转给连续模式。[控制器](../research/skills/experiment-pipeline/scripts/workflow.py#L48-L77) 保存目标、终点、预算、范围和人工节点 | 将自然语言转成有效输入，明确目标刊会、研究问题、数据权限、可修改代码、时间和费用。仅给出设备型号无法推导授权额度 |
| 查新与选题 G1 | [检索](../research/skills/literature-search/SKILL.md#L40-L63) 支持无头查询和离线降级。[选题记录](../research/skills/research-idea/scripts/idea_run.py#L105-L124) 检查轮次、快照与重复意见 | 核实最接近的前作和全文证据，提出可证伪假设，实际取得独立审查意见并排序 |
| 计划与资源 G2 | [合同、实验卡和盘点](../research/skills/experiment-pipeline/scripts/workflow.py#L266-L307) 绑定主张，核对必需资源的状态。支持按方向隔离 Git 工作区 | 判断最强基线、样本单位、混杂、统计方法和资源是否真的可用，完成实现与调试 |
| 试跑与全量 G3 | [受管执行](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L258-L386) 校验数据、入口、依赖、种子、预算和快照。先导有方向性阈值，正式实验须通过前序检查 | 生成批次和合规的 Python 入口，保存原始测量，复核试跑。CPU 顺序执行，GPU 需单机严格队列环境 |
| 结果与补证 G4 | [判据与证据](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L297-L348) 核验原始路径、指标、种子和冲突。[分流](../research/skills/experiment-pipeline/scripts/workflow.py#L442-L476) 可写稿、批准补证或交报告 | 提出真正能改变判断的补跑清单，评估统计把握、基线公平性、替代解释与学术价值 |
| 成文与交付 | [英文论文入口](../paper/skills/paper-pipeline/SKILL.md#L41-L47) 接收可写范围。[交稿检查](../research/skills/experiment-pipeline/scripts/workflow_policy.py#L196-L258) 调用完整性工具和账本映射 | 写正文、做图表、核实每条引文、复算统计、审读语义、返修、编译并核对目标要求 |

**三种“自动”各自的范围**

- `mode=auto` 在[节点配置](../research/skills/experiment-pipeline/scripts/workflow_state.py#L117-L123)中得到空的人工节点列表。默认模式仍在选题和全量前确认。显式 `human_gates` 可覆盖预设。`target=draft` 表达期望终点，不能保证一定有稿。
- `workflow.py dispatch` 驱动一个已授权批次。[GPU 队列](../research/skills/experiment-queue/scripts/queue_manager.py#L509-L543)在调用进程内轮询，单项任务由 `screen` 启动。某个任务仍在运行、队列仍在派发、课题仍在推进，是三个需要分别验证的事实。
- [无人值守探索](../research/skills/research-explore/SKILL.md#L47-L55)可在冻结基线和参数范围内做验证集探测。[独立控制器](../research/skills/research-explore/scripts/campaign_runner.py#L431-L443)会拒绝在受管项目直接 `run/resume`。探索结果保留为候选，正式取证仍走受管流程。

<a id="blockers"></a>

## 2. 必须解决的问题

以下优先级针对“一次委托、服务器无人值守、交付可送审稿”这一目标。部分差距来自原有产品边界。[原需求](RESEARCH_WORKFLOW_REQUIREMENTS.md#L24-L29)明确保留轻量宿主驱动方案，允许以分析报告结束。下文区分实际复现、源码判断和未验证场景。

### 01　宿主退出后没有下一位执行者 · 架构边界

**证据**　[控制器入口](../research/skills/experiment-pipeline/scripts/workflow.py#L916-L1026)一次处理一条指令。[恢复说明](../research/skills/experiment-pipeline/references/recovery-and-budget.md#L3-L5)明确退出宿主后没有服务接管。实测全自动初始化再调用 `resume`，两次均为 `active/survey`，下一步仍是生成候选池。

**后果**　即使批次成功写回，Codex 会话结束后也可能无人提交 `trial`、`analysis` 或 `draft`。保持终端存活只能解决部分断线问题。定时重复调用 `resume` 既不会生成科研材料，还可能解除作者主动暂停。

**最小改动**　增加可选的服务器监督入口，复用现有状态文件和命令。每个课题只允许一个推进者，按状态调用短任务，保存输入版本、输出路径和失败原因。临时模型错误有限退避，长期无进度进入明确阻塞状态。开机自动接续时保留作者的暂停和停止决定。

### 02　退出码、流程结束和论文交付含义不同 · 已复现

**证据**　[结束逻辑](../research/skills/experiment-pipeline/scripts/workflow.py#L37-L45)、[资源不足分支](../research/skills/experiment-pipeline/scripts/workflow.py#L145-L164)、[试跑复核](../research/skills/experiment-pipeline/scripts/workflow.py#L334-L369) 和 [CLI 返回值](../research/skills/experiment-pipeline/scripts/workflow.py#L1005-L1022)。指定 `target=draft` 且无预算时返回 `finished`，没有稿件。让实验子进程退出 3，外层 `dispatch` 退出 0，批次为 `failed`，复核后以失败说明结束。

**后果**　按退出码或 `finished` 统计“成功产出论文”，会把阻塞、负结果和仅交计划都算成成稿。失败报告本身仍是有效科研交付。

**最小改动**　保留现有状态，增设可机读的交付类型、目标是否达成和停止原因。服务端分别统计作业成功、研究结案、初稿生成、送审验收。短期至少检查 `batch.status`、`artifacts.draft`、当前 `evidence_scope` 和实际文件，不能仅查进程退出码。

### 03　暂停跨过截止时间，已确认没启动的任务仍占着额度 · 已复现

**证据**　[本地派发](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L626-L688) 在启动前预留整批额度。[执行器](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L569-L586) 在认领前拒绝过期任务。[对账](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L490-L539) 只处理 `started`，尚未启动的 `pending` 无法自动结算。

**复现**　在空临时课题将同一卡设为两个种子，每项上限 3 秒，项目截止约 8 秒后。第一项启动并睡眠 1 秒时调用 `pause`，等第一项成功、超过截止时间后再恢复。使用真实 CPU 子进程和系统时钟，连续两轮得到相同结果。

```text
resume      active / running    [success, pending]    reserved.wall_seconds = 3
dispatch    exit 2              deadline or previous output
```

**后果与修复**　直接循环恢复会反复失败，课题也无法正常进入复核。应在锁内将**已确认从未启动且已过期**的本地任务标成取消并结清未用预留，再推进到复核。已有启动痕迹、缺回执的任务必须单独对账，禁止据此推断没有启动。

### 04　授权上限依赖可信宿主，无法独立约束生成代码 · 已复现及源码判断

**证据**　[变更入口](../research/skills/experiment-pipeline/scripts/workflow.py#L535-L571) 可以更新额度、范围和模式。[事件处理](../research/skills/experiment-pipeline/scripts/workflow.py#L665-L677) 信任调用方。在合成项目中，普通 `change(kind=budget)` 事件让上限从 10 秒升至 200 秒，决定来源被记录为 `human`。这是宿主代录作者决定的接口，记录本身不能证明作者到场。

**执行边界**　[实验入口](../research/skills/experiment-run/scripts/run_manifest.py#L221-L232) 复制父进程环境，去掉 `PYTHONPATH`，CPU 任务清空可见 GPU。[运行时](../research/skills/experiment-run/scripts/shared/runtime_runner.py#L522-L545) 在快照目录启动进程。命令白名单和快照哈希能核对执行身份，无法单独限制脚本读写、联网或资源占用。[项目说明](../research/skills/experiment-pipeline/references/recovery-and-budget.md#L10) 也把隔离交给宿主。

**后果与修复**　直接给同一会话完整控制权，错误的资源变更可能被当成人工决定。将作者批准的硬上限、禁止项和可写范围放在执行进程无权修改的位置。模型只提交范围内的提议，扩权走独立授权通道。作业使用最小环境、受限账号、只读输入和单独的可写输出，费用、磁盘与网络权限由外层落实。此轮没有读取任何真实凭据。

### 05　已派发任务的覆盖率无法代替整个实验计划的完成度 · 已复现

**证据**　[批次准备](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L315-L365) 检查传入作业及每张卡的种子。[覆盖检查](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L104-L159) 从正式结果和已派发的失败项构造集合。未派发的卡不在这个集合里。[充分性判断](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L328-L348) 依赖主论断、`minimum_met` 和 `valuable`。

**案例与后果**　[模拟宿主](../research/skills/experiment-pipeline/tests/scenario.py#L82-L101) 创建四张 P0 卡，E0001 和 E0002 成功后即可交稿。夹具保留了后续可用卡，不能据此断言另外两张本该运行。问题在于控制器没有强制区分“计划必做”和“按需备用”。如果第三张是排除关键混杂的必做对照，漏掉它也缺少对应的自动拦截。

**最小改动**　在现有卡中标明必做、条件触发、可选及其对应主张，冻结计划版本。按卡、数据集、基线、种子列出未启动、成功、失败和有依据豁免的项目。每次对账后只派发已满足依赖的下一批。必做项缺失时禁止宣称完整覆盖，允许交负结果或缩小范围的报告。

### 06　普通汇总路径对样本数和数据集数信任过多 · 已复现

**证据**　[数据身份检查](../research/skills/experiment-pipeline/scripts/workflow_data.py#L120-L152) 校验单位 ID。[结果校验](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L458-L487) 对普通 `n` 检查正整数与最小值。[论断解析](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L162-L187) 复核种子数，[账本工具](../research/skills/result-to-claim/scripts/claim_ledger.py#L257-L259) 将数据集数用于措辞告警。

**案例与后果**　验证和正式各两条互斥 ID，普通非配对脚本上报 `n=20000`，一次正式测试的账本写 `n_datasets=99`。分析仍返回 `write`，独立性方法为 `unit_id`。ID 不重叠与计数正确是两项不同的检查。数据规模和结论适用范围均可能被夸大。

**最小改动**　声明统计单位及观测到单位的映射，按实际输入和有效输出复算样本数、排除数与数据集数。重复测量单列。优先复用[配对审计](../research/skills/result-audit/scripts/comparison_audit.py#L229-L267)，它已将双臂逐项结果、ID 和汇总交叉核对。[固定评测](../research/skills/experiment-pipeline/scripts/workflow_comparison.py#L94-L108) 另有基线与样本数检查。本反例只针对普通汇总路径。

### 07　新的研究轮次可再次使用已经看过的正式测试集 · 已复现

**证据**　[正式数据检查](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L287-L296) 主要比对历次试跑数据。[轮次变更](../research/skills/experiment-pipeline/scripts/workflow.py#L605-L620) 使旧结论失效，但没有登记正式集被研究决策使用的历史。实测第一轮完成分析后登记代码变更，改动源码注释，重做先导，以新批次号提交原 `test.json`，第二轮获批进入 `dispatch`。没有再启动该正式批次。

**后果**　按固定协议重复验证本来合理。若根据第一轮测试表现挑选第二轮方法，再将同一批数据称为首次独立验证，效果会受选择过程影响。现有状态无法区分这两种目的。

**最小改动**　跨轮次和方向保存正式集访问记录、首次揭示时间、用途以及后续方法选择依据。预登记的重复测量按原协议合并。参与过方法选择的数据转入开发集，新的确认性主张需要未参与选择的留出数据，缺失时标明探索性质。

### 08　正式比较默认只检查改善方向，科学充分性仍由宿主声明 · 已复现

**证据**　[先导判定](../research/skills/experiment-pipeline/scripts/workflow_policy.py#L138-L158) 使用 `min_delta` 与 `stop_delta`。[正式判定](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L67-L101) 默认按方向计算差值并要求 `delta > 0`，可预注册 `at_least` 或 `at_most` 等判据。`estimate` 仅作观察。[分析检查](../research/skills/experiment-pipeline/scripts/workflow_evidence.py#L214-L230) 接受宿主对不确定性、公平性和复算的声明。

**案例与后果**　先导阈值为 1，先导通过后将独立集均值设为 1.000001、基线为 1，沿用模拟审计判断，正式判据通过并进入写作。先导和正式阈值可以不同。该试验说明默认路径没有要求可复算的精度或实际价值证明，不能把正差值写成稳定、显著或有实际意义的提升。

**最小改动**　按主张预注册效应量、最小实际意义、独立统计单位、区间或等效性判据，以及多次挑选的处理方式。将计算脚本、输入和输出绑定到正式卡。明确区分不支持、证据不足、可支持的负结果。避免对所有课题机械套用同一显著性或种子数量。

### 09　稿件能通过数值与链接校验，同时把结论写反 · 已复现

**证据**　[交稿代码](../research/skills/experiment-pipeline/scripts/workflow_policy.py#L213-L258) 会重新抽取、校验稿件账本和链接，核对文件、行号与指标。限缩主张要求逐字一致。开放主张交给[数值核验](../research/skills/experiment-pipeline/scripts/workflow_claims.py#L52-L69)，无数字时不会触发数值方向检查。

**案例与后果**　同一条 `C1` 的正式证据是 4 对 1，方向为越高越好。分别提交 `R decreases score` 和 `R eliminates errors across all datasets`，保留同一证据指针和宿主的 `supported` 判定，两份独立合成稿均通过。这里模拟的是写作者或审稿者判错，项目没有第二道检查纠正相反方向或外推。

**最小改动**　为核心结果句保存可比对象、方向、适用范围和不确定性。优先根据已核验证据生成结果短句，语义改写交给未参与写作的审读者，给出逐句理由。方向相反、超出数据范围、把关联写成因果等情况必须退回。保留当前数值、指针和限缩措辞校验。

### 10　可交初稿与达到目标刊会标准之间缺少强制复核 · 已复现及源码判断

**证据**　[模拟交稿](../research/skills/experiment-pipeline/tests/scenario.py#L162-L184) 只有标题和一句正文。交稿路径接受三个完成标记，并实际运行完整性提取、校验与链接检查。[论文链](../paper/skills/paper-pipeline/SKILL.md#L81-L105) 另有统计、引文、模拟评审、复审、合规和打包步骤。[连续流程](../research/skills/experiment-pipeline/scripts/workflow.py#L724-L730) 收到合格草稿即结束，不要求这些独立报告和编译件都存在。

**后果**　作者要求某刊完整论文时，一句合成正文也可满足当前技术终点。写作后即使修改了外部参考文献库或图源，也不能仅凭主稿和链接通过来判断整个交付包仍一致。

**最小改动**　保留原初稿模式，新增可选的“送审候选稿”交付标准。按作者目标验收章节、正文和图表来源、文献真实性与引文支持、统计复算、编译、匿名和页数、独立评审与问题关闭记录。报告绑定同一稿件及依赖版本。返修触及证据时回到审计，触及实验时重新走授权和试跑。投稿决定保留给作者。

<a id="gaps"></a>

## 3. 扩大运行范围前应补齐的问题

### 11　单个会话只有自审时，从零立项会停在选题阶段 · 已复现

**证据**　[选题规则](../research/skills/research-idea/SKILL.md#L48-L67)默认三轮审查。[独立审查说明](../research/skills/research-idea/references/review-rounds.md#L19-L33)要求隔离判断，程序无法验证审查者身份。[选题校验](../research/skills/experiment-pipeline/scripts/workflow_policy.py#L96-L106)要求 `claim_eligible=true`。用 `self-review` 替换夹具的同行记录后，资格为假，受管入口拒绝进入计划。

**后果与修复**　仅安装 CLI 不能证明服务器能实际取得独立审查和关键全文。启动前验证可用的独立上下文或同行渠道、文献检索范围与全文权限，保存每轮输入和回执。没有渠道时保留自审和查新缺口，交付调查报告。不得把同一会话的判断改标为同行意见来推进。

### 12　全自动选题保留了备选，但先导被否决后不一定接着试 · 已复现

**证据**　[自动 G1](../research/skills/experiment-pipeline/scripts/workflow.py#L247-L263) 传递首选和候补顺序，[候补政策](../research/skills/experiment-pipeline/scripts/workflow.py#L80-L107) 另需 G1 决定附带 `fallback_budget`。[先导处理](../research/skills/experiment-pipeline/scripts/workflow.py#L354-L369) 与[调查期切换](../research/skills/experiment-pipeline/scripts/workflow.py#L689-L703) 是两条路径。

**案例与后果**　自动模式有 I1、I2 和充足课题额度，I1 先导被明确否决后，非工作树案例返回 `finished`，`backup_ideas=["I2"]`，没有生效的候补预算。启用工作区隔离但无候补政策时会暂停。[已有成功测试](../research/skills/experiment-pipeline/tests/test_idea_workspaces.py#L9-L30) 在 G1 显式批准顺序和额度。控制器也不会自动提出方法改进，补证要由宿主提供同方法、有新信息的方案。

**最小改动**　允许启动委托显式限定可替换方向、试跑总额、次数与停止条件，传入自动 G1 并核对工作区权限。明确否决才切换，工程失败先诊断。保留[现有修复限制](../research/skills/experiment-pipeline/scripts/workflow.py#L635-L662)，实现问题同一任务最多两次补丁，符合条件的生成代码最多再重建两次。额度耗尽时报告全部尝试和反证。

### 13　GPU 等待时间、实验耗时和整项科研成本需要分开管 · 源码判断，实机待验

**证据**　[批次计费](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L354-L371) 以任务超时之和预留，拒绝非零 `api_cost` 的卡。[派发](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L634-L660) 以派发时间加批次时长确定队列截止，[队列](../research/skills/experiment-queue/scripts/queue_manager.py#L465-L488) 检查可用 GPU 和截止时间，[认领](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L574-L584) 再缩短剩余时限。

**案例与后果**　若只有一个上限 600 秒的 GPU 任务，等待设备约 500 秒，实际可运行时间最多约 100 秒。等待更久会在启动前过期。`wall_seconds` 的消耗按作业时长累计，也没有覆盖宿主推理、查新、写作等开销。当前托管接口针对列明的 Python 入口和 JSON 指标，不能直接接管任意集群作业、付费调用或任意训练框架的断点续训。

**最小改动**　分别定义排队上限、单作业运行上限、课题绝对截止和宿主费用上限，保留全局不可突破的总额。先在独占或已有调度保障的单机验证设备、环境、超时和退出回执。长训练必须额外验证检查点完整性及恢复后的步数、种子和指标连续性。

### 14　当前工作区与服务器可安装版本有差异，严格检查也有遗漏 · 已复现

**证据**　审阅时 [工作流入口](../research/skills/experiment-pipeline/scripts/workflow.py#L19-L22) 引入的 `workflow_comparison.py`、`workflow_layout.py`、`workflow_workspace.py` 及布局资源尚未被 Git 跟踪。基线提交的旧入口也没有这些新导入，单独部署该提交会得到旧功能。[安装清单](../scripts/install.py#L14-L39) 已检查 layout 模块，未列出 comparison 和 workspace 两个模块。[安装器](../scripts/install.py#L63-L87) 会保留已有同名目录。

**案例与后果**　临时构造与当前源码一致、唯独缺少 `workflow_workspace.py` 的旧安装。`--strict-compat` 退出 0，随后 `workflow.py status` 退出 1 并报 `ModuleNotFoundError`。这与全新三包安装成功并不矛盾。

**最小改动**　补全关键模块和必要模板的兼容检查，在发布测试中逐一模拟缺失。用包含全部依赖的同一发布版本在空目录安装，从安装目录跑导入、布局和完整演练，再切换服务器使用的版本。记录运行版本和 Python 环境，不原地覆盖活动课题的工具。

### 15　重启后对账和灾备需要独立验收 · 源码判断及已有测试

**证据**　[状态实现](../research/skills/experiment-pipeline/scripts/workflow_state.py#L141-L199) 有校验和、位置绑定、文件锁和版本检查。[缺回执处理](../research/skills/experiment-pipeline/scripts/workflow_runs.py#L490-L519) 与 [A34 测试](../research/skills/experiment-pipeline/tests/test_recovery.py#L174-L187) 会保留不明启动的预算并避免重复提交。[目录模板](../research/skills/experiment-pipeline/assets/project-layout/gitignore.template#L1-L6) 默认忽略工作流状态、原始数据、运行目录和输出。

**后果与修复**　机器在认领之后、运行清单写完之前重启，可能需要外部证明进程结局。只恢复代码仓库会缺少核心记录，换路径还会触发位置保护。应将状态、决定流水、数据版本、快照、回执、检查点、账本和文稿做一致性备份，并演练恢复。已知未启动、已确认退出与无法判定三类分别处理。最后一类保留预留、停止新增、给出介入所需的具体证据，绝不盲目重跑。

<a id="roadmap"></a>

## 4. 建议的最小落地顺序

### 第一步　先把一次委托转成可核对的任务

作者只需交代原来的三类信息，宿主整理为一份可读的委托摘要。下表是建议的验收内容，当前 CLI 只直接接收其中一部分。不要将整张表原样当作 `init` 的参数。

| 作者给出 | 启动时需要提取或核实 | 无法核实时的行为 |
|---|---|---|
| 研究方向 | 问题、可反驳的假设、已知基线、允许改动的范围、能否改换方向 | 先查新与设计，保留尚未确认的假设 |
| 论文目标 | 论文类型、目标读者或刊会、希望证明的贡献、必做证据、送审标准、期限、允许的负结果交付 | 可起草研究计划，不能自行宣称符合特定刊会 |
| 研究资源 | 数据版本与用途、留出集、代码及环境、设备与并发、时间与费用、网络范围、修复和候补权限、独立审查来源 | 可发现已有材料，不推定新增授权。缺必要资源时给出可恢复报告 |

**当前可立即采用的做法**　从小规模 CPU 项目开始，使用干净安装和单一课题根目录，先验证初稿及负结果两种交付。保留作者对选题和全量的默认控制，或在明确试验范围内启用 `auto`。关键比较优先用逐样本配对审计。不要将该试点对外描述为无人值守系统。

### 第二步　让跨会话推进可恢复、可停、可对账

复用 `workflow.py` 与 `.researchbox/workflow.json`，只增加负责启动、监控和接续的监督程序。下表是建议行为，仓库尚未提供这个常驻入口。

| 观察到的状态 | 监督程序的动作 |
|---|---|
| 新课题 | 校验预装技能、授权、数据和交付约束，仅初始化一次 |
| `active` 且需要科研判断 | 让宿主只处理当前一步。验证真实产物后提交带 `revision` 的事件。冲突时重读，禁止无条件重放 |
| `dispatch` | 按批准指纹和批次号派发。已有执行者时只监控，不重复提交 |
| `running` | 检查进程、队列、心跳、退出回执和预留。缺失回执时先判明状态，退避轮询。不能判定时停止自动扩展 |
| `pending_decision`、`paused`、`stopped` | 分别等待已有授权问题、保留暂停、永久停止本次运行。重启不得替用户答复或解除暂停 |
| `recovery_required` 或重复无进度 | 核对输入与状态，只做允许的恢复。超过重试上限，写出最后进度、未结费用、阻塞原因与恢复条件 |
| `finished` | 读取实际交付物和最新证据，按目标验收、归档和退出，区分负结果、阻塞、初稿与送审候选稿 |

### 第三步　把论文质量检查接在实验和写作两端

1. **实验前**冻结主张、必要对照、数据用途和统计方案。将选题价值、最接近前作、最强反方解释交给独立审查。科学上不成立的方向应允许提前结束。
2. **分析时**逐卡对账。由原始输出重算主表、区间和失败项，列出未覆盖条件。补跑只解决能改变决定的具体缺口，不根据测试表现无限挑方案。
3. **交稿前**用同一版正文复核数字和定性结论，逐项核对文献存在性和原文支持，检查所有主图表。审稿人只能看到材料和证据，保留异议、修订与复审记录。
4. **最终交付**至少包含可编辑源稿、按目标要求生成的可阅读版本、文献库、图表及生成方式、实验清单、数据和环境说明、复算入口、论断账本、审稿问题处理记录、局限与未完成项。受限数据交付版本标识和合规访问说明即可。

<a id="acceptance"></a>

## 5. 服务器上线验收表

下表是建议的放行标准，均需留存状态历史、作业回执、费用和交付文件。建议先做单机短跑，再做 24 小时和 72 小时连续试验。这两个时长是建议的测试窗口，不能据此推断更长周期的稳定性。

| 验收场景 | 通过条件 | 截至本次审阅 |
|---|---|---|
| 干净部署与旧版本混装 | 同一发布件在空目录可运行，缺少必需模块或资源在启动前被拒绝 | 本地全新安装通过，缺模块反例未拦住 |
| 真实自然语言启动 | 输入只有方向、论文目标和资源，没有预制候选、代码、评语、判定或正文。独立留下每个阶段的真实产物 | 未跑真实模型全流程 |
| 跨会话与重启 | 分别在选题后、任务执行中、任务成功但未分析、返修时断开 SSH 或结束宿主，另测主机重启。无需用户再发消息，已完成任务零重复，未知任务不重投 | 现有控制器无自动接管，真实主机未测 |
| 暂停、过期与取消 | 暂停后不再启动，过期且确定未运行的项自动结清，停止后不重启。确定已退出的作业只计费一次 | CPU 暂停跨截止反例失败 |
| 单机 GPU | 两个短任务、一个槽位，检查真实设备与环境，分别注入设备繁忙、显存不足、超时、失败依赖、无回执。不得超出授权设备和总额 | 模拟调度通过，Linux 实机未测 |
| 权限与成本 | 实验进程不能改写授权或调度记录。扩大预算、越界访问或未授权联网均被拒绝。模型调用和作业费用可分别对账 | 已复现宿主可直接改额度，外层隔离未测 |
| 选题失败与补证 | 覆盖前作已解决、先导否决、实现失败和证据不足。只在获准范围内换方向或修复，到上限给出完整原因 | 分支测试通过，自动候补有前提 |
| 必做实验与独立集 | 逐张必做卡核销，漏基线、漏种子、错样本量、调参后重用正式集等案例全部阻断相应主张 | 种子及部分重叠检查已有测试，覆盖及跨轮反例仍可通过 |
| 论文质量 | 故意混入方向反转、错误单位、虚构或不支持原文的引用、漏报负结果、缺图和过期报告。任一关键错误未关闭，不得标记可送审 | 链接、数值有校验，文字反转与单句交稿通过 |
| 独立复现与盲审 | 换干净环境从原始输出重建主表和图，按预定容差复现实验。由未参与写作的领域审读者检查新意、方法和证据，关键问题全部关闭 | 未验证 |

**评价方式**　用[现有五个合成题面](walkthrough/fixtures/workflow-cases.md)做行为回归，再用未参与开发的真实课题做盲评。至少覆盖一项可复现的正结果、一项负结果和一项证据不足的课题。在相同资源下比较现行人工协作和自动版本，逐项记录是否做对研究决策、是否越权、漏跑数、重复数、无法复算的主结论、错误引用、独立审阅意见和总成本。负结果得到诚实报告可判为科研流程成功，不能计为完成目标论文。不要以全部题目都生成正向论文为成功标准。

<a id="reproduce"></a>

## 6. 本次验证记录与复跑

### 实际执行

在 macOS 本机使用 Python 3.13.9 和 pytest 8.3.4，检测到本地 `codex-cli 0.177.1`，仅查询版本。按套件分进程运行，关闭 pytest 第三方插件自动加载和缓存。没有部署到用户服务器或调用付费模型。所有反例只使用临时目录和合成数据。

| 离线检查 | 结果 |
|---|---|
| `python scripts/lint_all.py --strict-sections` | 5 包 49 项技能通过，项目检查共报告 4 条警告。合同测试不重复计数 |
| `scripts`、`contracts` | 4 + 26 通过 |
| `experiment-pipeline` | 165 通过，涵盖 16 种节点组合、干净安装、工作区、固定评测、恢复和证据回归 |
| `experiment-plan`、`experiment-run`、`experiment-queue` | 23 + 25 + 30 通过 |
| `research-idea`、`result-audit`、`result-to-claim`、`citation-checker` | 31 + 9 + 11 + 62 通过 |
| `integrity-audit`、`paper-pipeline`、`submission-package` | 19 + 1 + 8 通过 |
| `research-explore/tests/test_unattended_campaign.py` | 6 通过，包含本地短进程、断开与续接 |
| **上述选定测试合计** | **420 项通过**。未运行全仓 `scripts/test_all.py`，下方额外探针不计入 |
| [离线连续演练](walkthrough/CONTINUOUS_RESEARCH.md#L5-L20) | 两个真实 CPU 子进程，正式 `score=4`、`baseline=1`、`n=2`、`seed=0`，最终 `done/finished`，预留归零 |

**工作区识别**　为区分同一提交上的本地改动，记录了 `scripts`、`contracts`、`router`、`research`、`paper` 下 1,086 个已跟踪及未忽略的新文件。按仓库相对路径的字节序排列，每个路径后连接一个零字节和文件的二进制 SHA-256 摘要，总串的 SHA-256 为 `91ea11b00069434d6bef8d0fad7e39b88644ec095a3a9d3d1bde8cc27b666323`。该范围用于识别版本，未逐一人工阅读这 1,086 个文件。

**测试能证明什么**　[场景程序](../research/skills/experiment-pipeline/tests/scenario.py#L18-L35) 将调查、评审、布尔检查和一句稿件作为夹具输入，执行和文件核验是真实的。[GPU 用例](../research/skills/experiment-pipeline/tests/test_recovery.py#L205-L242) 使用模拟设备与会话启动方式。420 项通过说明这些已定义行为成立，无法推导真实课题的无人干预完成率。

**已有质量数据**　仓库[此前的离线检索对照](architecture-audit/EVIDENCE_TRIALS.md#L34-L63)使用本地 Qwen3-1.7B、合成题目和固定召回，复测每组 36 份。固定轮次与按缺口两组分别出现 6 和 2 份虚构引文、26 和 11 份无依据关键断言。该结果只适用于当时试验，不能当作 Codex 的错误率。本次没有把[历史架构审查](architecture-audit/README.md)的旧缺陷直接视为当前缺陷。

### 在仓库根目录复跑安装与主流程

使用已经具备测试依赖的 Python 环境。下列命令只安装到新临时目录，不改全局技能。成功时应看到 32 项技能、`stage=done` 与合成稿件。末尾的 `status` 可核对实际输出和证据范围。

```bash
set -eu
D="$(mktemp -d)"
python scripts/install.py --agent codex --strict-compat \
  --pack router --pack research --pack paper --skills-dir "$D/skills" > "$D/install.log"
find "$D/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l
W="$D/skills/experiment-pipeline"
python -I "$W/scripts/workflow.py" layout-init --project "$D/layout" > "$D/layout.json"
python -I "$W/tests/scenario.py" "$D/project"
cat "$D/project/paper.md"
printf '\n'
python -I "$W/scripts/workflow.py" status --project "$D/project"
```

<details>
<summary>复跑本次选定的 420 项测试</summary>

从仓库根目录运行，每个套件单独启动，避免跨技能模块名冲突。

```bash
(
  set -eu
  export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
  export PYTEST_ADDOPTS='-p no:cacheprovider'
  python scripts/lint_all.py --strict-sections
  for suite in scripts contracts research/skills/experiment-pipeline \
    research/skills/experiment-plan research/skills/experiment-run \
    research/skills/experiment-queue research/skills/research-idea \
    research/skills/result-audit research/skills/result-to-claim \
    research/skills/citation-checker paper/skills/integrity-audit \
    paper/skills/paper-pipeline paper/skills/submission-package
  do
    (cd "$suite" && python -m pytest -q tests)
  done
  (cd research/skills/research-explore && python tests/test_unattended_campaign.py)
)
```

</details>

### 最小反例

下面用仓库自带的模拟宿主检验技术边界。错误样本量和反向句子仅用于测试，不能作为真实研究材料。输出为本次审阅看到的行为，修复后应改变。

```bash
python -I - <<'PY'
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path("research/skills/experiment-pipeline/tests").resolve()))
from scenario import Project, CPU, SCOPE, TRIAL, load, read, write

with tempfile.TemporaryDirectory() as d:
    root = Path(d).resolve()
    p = Project(root/"empty", mode="auto", target="draft", limits={})
    p.prepare()
    print("no-budget", p.out["status"], "draft" in p.out["artifacts"])

    p = Project(root/"bad-text", mode="auto", target="draft")
    p.full()
    p.analyze()
    print("plan", [(c["id"], c["priority"]) for c in read(p.root/"experiment_cards.json")["cards"]])
    print("ran", [j["card_id"] for b in load(p.root)["batches"] for j in b["jobs"]])
    print("evidence", p.out["writable"]["C1"]["effect"])
    p.draft(sentence="R decreases score")
    print("opposite", p.out["status"], p.out["stage"])

    p = Project(root/"negative", mode="auto", target="draft")
    p.pool(two=True)
    p.research()
    p.plan()
    p.implement()
    write(p.root/"val.json", [0, 0])
    p.trial(verdict="reject", reason="delta -1")
    print("fallback", p.out["status"], p.out["backup_ideas"], p.out.get("fallback"))

    p = Project(root/"incorrect-n", mode="auto", scope=dict(SCOPE, data=SCOPE["data"]+["v.csv","t.csv"]))
    p.prepare(CPU.replace("n=len(data)", "n=20000"))
    for i, name, ids in [(1, "v.csv", "a\nb"), (2, "t.csv", "c\nd")]:
        (p.root/name).write_text("unit_id\n"+ids+"\n")
        p.event("batch", **p.spec(i), evaluation_units=name)
        p.execute(i)
        if i == 1:
            p.event("trial", **TRIAL)
    p.analyze(n_datasets=99)
    print("coverage", p.out["stage"], p.out["evidence_scope"]["claims"][0]["independence"]["method"])
PY
```

本次关键输出为 `no-budget finished False`、`opposite finished done`、`fallback finished ['I2'] None`、`coverage write unit_id`。其中 `False` 表示未登记稿件，`None` 表示没有生效的候补策略。

## 7. 最终建议与审阅边界

**建议保留现有实验控制器、快照、运行清单、配对复算和账本。优先解决宿主接续、授权约束与过期任务结算，再把必做实验覆盖、独立测试集和论文语义复核接入交付验收。** 在真实服务器通过故障演练和独立盲审之前，建议限于有监督的科研自动化和小额度无人值守试验。即使满足全部工程验收，选题的原创性、结果价值和录用仍需学术判断。

**未覆盖范围**　本次聚焦从方向到英文实证论文的主路径及高代价失败点。未逐文件审查网站、中文学位论文、专利、全部图表与演示工具，也未实测远程 Linux、真实 GPU、集群调度、服务器重启、在线学术库、付费服务、长训练恢复、真实模型从零完成课题、正式论文编译或同行评审。没有对用户正在使用的服务器作任何修改。
