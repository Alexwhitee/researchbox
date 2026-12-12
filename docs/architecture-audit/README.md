# ResearchBox 系统架构审查

2026-12-12 · 基线 `695e076` · 历史对照 `8699519` · 单研究者、本地 CPU、模拟队列

**从零设计时，我会保留单项直达、连续受管两种模式及确定性执行核心，减少规定研究思考顺序的规则。第一批改动应修正暂停、证据绑定与交稿复核。整套重写缺乏依据。**

当前最严重的失败发生在两个方向。系统允许一个已暂停的课题重新派发任务，也允许与原始结果相反的正面主张进入交稿流程。与此同时，它要求候选数和评审轮次，却能接受三次相同的评审内容。把更多判断写成状态或布尔值，无法弥补这些缺口。

- [实验方法、结果、边界与复跑](EXPERIMENTS.md)
- [49 项技能建议及 27 个历史合并模式](SKILLS.md)
- [逐条运行记录与匿名评分](observations.jsonl) · [离线反例脚本](probe.py) · [规则压力测试](stress.py)

仅新增审查材料。两项最小改动与模型对照组均在临时归档副本中构造。下述建议没有部署。

## 审查结论速览

| 问题 | 证据 | 建议 |
|---|---|---|
| 是否过度编排 | 有价值的审批、运行、恢复机制与可重复填报的科研判断并存 | 保留执行控制，减少对研究顺序的规定 |
| Prompt 是否过长 | 压缩两入口后九题累计输入减少 15.5%，扣除缓存后只少 1.1%，保留题方向反转 | 不设全局字数指标，优先减少无关读取 |
| 当前模型能否接管 | 六道保留题两个版本主判断均通过，精简版一次遗漏预留说明；短答不覆盖自主长跑 | 让模型选路径，程序保管授权和可复算事实 |
| 先删什么 | 49 个入口未发现有充分证据应整项删除者，15 组相同 Python 实现有明确维护成本 | 先统一证据语义和同步检查，保留单技能安装 |

## 1. 设计成败要看什么

依据[连续科研需求](../RESEARCH_WORKFLOW_REQUIREMENTS.md#L13)和[科研保真规则](../../contracts/FIDELITY.md#L5)，最小合格系统要同时满足四件事。

1. **自主完成获准任务。** 一次性查文献、快评、修稿、画图可直接结束。连续推进要记住目标、停止条件和权限。顺利完成的默认流程只询问 G1、G3。
2. **能停、能续、能对账。** 同一课题内的多个会话不能重复消费一次批准。运行身份未知时保留预留。停止、暂停、任务结束具有不同含义。
3. **能从成品倒查来源。** 从一句结果或图中一个数字，找回相应论断、指标、样本、运行、输入和版本。更正后原来的发布资格必须可失效。
4. **能说清不知道什么。** 文献缺失、方法无效、数据不足和权限不足对应不同结论。完成了流程不代表获得了可信科研结果。

实际架构中已存在双模式。[总入口](../../router/skills/research-router/SKILL.md#L31)允许直达，[实验入口](../../research/skills/experiment-pipeline/SKILL.md#L31)将连续任务交给控制器。把两种模式重新包装成新框架不会自动产生收益。

## 2. 五张关系图

### 2.1 技能发现与调用

```mermaid
flowchart LR
 U[自然语言与课题材料] --> H[宿主]
 H -->|明确任务| S[专业技能]
 H -->|跨链或不确定| R[research-router]
 R --> E[实验链 17]
 R --> P[英文稿 14]
 R --> T[学位论文 8]
 R --> F[图与汇报 9]
 E -->|论断与证据| P & T
 P & T --> F
 S -->|已受管的动作| W[experiment-pipeline]
 E --> W
```

按入口正文识别出 321 条有向名称提及，包含排除条件和反向跳转。它们不能全部当成调用。例子是 router 要求规划前有合同，实验入口在普通咨询中允许仅有 claim 清单。应将草拟方案与冻结可执行实验分开。逐项关系见[技能表](SKILLS.md)。

### 2.2 模型、工具与外部数据

```mermaid
flowchart TD
 H[Codex 或 Claude Code] -->|按需读| K[技能与参考资料]
 H -->|JSON 事件| W[工作流 CLI]
 H --> L[文献检索和下载]
 L -->|取决于模式| A[公开学术接口或机构页面]
 H -->|独立复现任务| RR[run_agent]
 RR -->|精确模型身份与用量核对| M[Anthropic]
 H --> C[citation-checker]
 C -->|可选且显式授权| O[OpenAI 匹配]
 H --> G[期刊插图]
 G -->|可选外发| I[OpenRouter 图像端点]
```

核心控制器没有主动调用宿主模型。另查到[复现 Agent](../../research/skills/paper-reproduction/scripts/run_agent.py#L514)、[引用匹配](../../research/skills/citation-checker/scripts/citecheck/matcher.py#L27)和[示意图工具](../../presentation/skills/data-plotting/references/journal-figures/scripts/generate_openrouter_schematic.py#L22)。引用工具显式提供参数才请求外部模型，失败会退回带标记的启发式分数。[技能默认调用](../../research/skills/citation-checker/SKILL.md#L48)跳过该分数。该支路的固定模型名不能代表全项目。对照实验仅使用现有 Codex 登录和合成题，未调用这些付费支路。

### 2.3 研究资料与权威状态

```mermaid
flowchart LR
 A[检索池与证据卡] --> B[idea-state 与评审快照]
 B --> C[合同 C1]
 C --> D[实验计划及执行卡]
 D --> E[源码与输入快照]
 E --> F[运行清单及指标]
 F --> G[复算与审计]
 G --> H[论断账本]
 H --> I[稿件句子 C001 与映射]
 I --> J[论文或图表]
 H -->|更正| K[影响定位与重审]
 K --> I
```

| 数据 | 写入方 | 读取方与失效条件 |
|---|---|---|
| 选题、查新、审查快照 | [idea_run](../../research/skills/research-idea/scripts/idea_run.py#L94) | 验证报告及控制器读取。假设、证据或相关资源改变时重审 |
| 研究主张、卡片、协议 | 宿主拟定，合同工具与 [projected](../../research/skills/experiment-pipeline/scripts/workflow_runs.py#L64) 检查 | 冻结时根据真实回执恢复依赖关系。不能通过手改完成状态获得执行资格 |
| 授权、预留、决定 | [workflow_state](../../research/skills/experiment-pipeline/scripts/workflow_state.py#L111) | 加锁后由各 CLI 读写。地点改变、校验和异常、过期 revision 分别处理 |
| 运行身份、产物 | [worker](../../research/skills/experiment-pipeline/scripts/workflow_runs.py#L367) 和 run_manifest | reconcile 与 formal_sources 核对。输入、指标或回执变化应失效 |
| 账本、可写集合、句子映射 | 宿主填账，evaluate 裁定，finish_draft 登记 | 写作链只读。图表映射可选，缺失时须人工复核 |
| PIPELINE.md 与 handoff.md | 控制器追加或生成，路由也要求手记 | 可读视图。已有手记需保留，不能据其文字恢复授权 |

### 2.4 决策和权限

```mermaid
flowchart TD
 Q[用户的目标与限制] --> H[宿主解释并登记]
 H --> G1[G1 方向]
 G1 --> G2[G2 实施和试跑]
 G2 --> V[冒烟与先导]
 V --> G3[G3 正式批次]
 G3 --> X[核对指纹和额度、预留、领取、对账]
 X --> G4[G4 分析后决定]
 G4 -->|明确批准同一补跑清单| X
 G4 -->|新正式范围| G3
 G4 -->|证据允许| D[本地初稿或章节建议]
 G4 -->|受限或无新信息| Z[分析报告]
```

四个开关决定谁作决定。它们不能授予新资源。宿主把自然语言译成事件，[decide](../../research/skills/experiment-pipeline/scripts/workflow.py#L170) 核对请求身份和决定来源，但不能确认人是否真的说过某句话。校验和解决误改检测，同权限进程可以写文件，不能将它解释为身份认证。冻结入口[继承子进程环境](../../research/skills/experiment-run/scripts/run_manifest.py#L223)，[运行器](../../research/skills/experiment-run/scripts/shared/runtime_runner.py#L524)负责启动。项目文档也明确把网络和访问隔离交给[宿主](../../research/skills/experiment-pipeline/references/recovery-and-budget.md#L10)。本轮使用干净环境，不含生产凭据，未发现或声称实际外泄。

### 2.5 分发与重复维护

```mermaid
flowchart LR
 U[上游来源与本地移植] --> P[各技能 PROVENANCE]
 P --> S[可独立复制的目录]
 R[复现包内共享运行器] --> X[experiment-run 副本]
 R -.内容相同.-> Y[research-explore 副本]
 C[仓库 contracts] -->|安装器附带| W[experiment-pipeline/scripts/contracts]
 S --> I[按包安装]
 I -->|同名保留，部分工具比对| H[宿主实际技能目录]
```

[安装器](../../scripts/install.py#L14)保留同名本地目录，仅检查列举的部分工具。拷贝一个技能和安装一套连续流程的可用能力不同。独立复现保留 README 和原始命令语义，探索模式保留验证集边界。不可把两者的成功标记直接当成正式论文证据。代码副本和许可信息应核对 [UPSTREAM](../UPSTREAM.md)、[来源登记](../../LICENSES.md)及各技能原始记录。

## 3. 按影响排序的发现

以下标注“复现”的条目来自真实脚本与合成输入。模型声明错误的案例是故障注入，不能解读为实际模型出错频率。

### P0.1　暂停后仍可启动新任务 · 复现

- 最小路径为自动课题获准试跑，尚未派发时执行 `pause → record(change, code) → record(batch, trial) → dispatch`。没有 resume，产生 1 份真实 CPU 回执并成功。没有额外获得超出原上限的资源，但违反了暂停意图。
- [record 先处理变更](../../research/skills/experiment-pipeline/scripts/workflow.py#L443)，[change 重置 active](../../research/skills/experiment-pipeline/scripts/workflow.py#L366)。资源、协议与方向变更也恢复 active，普通预算更新、展示和模式变更保持暂停。stop 对照拒绝启动。
- 建议让暂停独立于科研阶段。变更可以使旧批准失效，恢复提交需显式 resume。仅保留 paused 的临时变体使上述路径回执从 1 降到 0，全部 77 项原流程测试通过。正式修复需覆盖暂停期间削减已批准预算及队列中的待执行项。

### P0.2　交稿可以引用同一文件里的另一项指标 · 复现

- 执行合成正式实验，账本指向 `metrics.json#score`，稿件账本改用同一文件的 `#baseline`，正文和引用摘录照旧。控制器接受。原因是[交稿逻辑](../../research/skills/experiment-pipeline/scripts/workflow_policy.py#L324)只比较井号前路径。
- 临时变体比较完整指针后拒绝错键，原有 77 项通过。正式方案按既有指针语法解析文件、键与可选定位，对合法别名建立兼容测试。仅比较文本可能误拒绝等价路径。

### P0.3　形式完整可掩盖反向结果 · 复现

- 合成先导支持后，正式候选分为 0，基线为 1。沿用模拟宿主的正面结论及全真检查项，系统仍允许写出 `R increases score` 并交稿。将审计文件缩为一个字符，全部声明为真时也进入 write。
- [先导判定](../../research/skills/experiment-pipeline/scripts/workflow_policy.py#L132)复算方向，[正式分析](../../research/skills/experiment-pipeline/scripts/workflow_policy.py#L160)验证来源、选定标量及覆盖，但未将这组正式差值与主张绑定。试验组与正式组使用相同样本、仅改变序列化空白，宿主声明独立后也进入 write。[说明文件](../../research/skills/experiment-pipeline/references/continuous-workflow.md#L45)已承认哈希不能证明独立性。
- 对已声明比较对象和方向的正式论断，从冻结产物复算效应，登记单位、方向、评测单位交集与适用判据。不要把先导阈值自动套到正式结果。暂时没有逐样本材料时给出“无法独立核验”，仍可交付分析。保留严谨负结果和非比较性论断。

### P0.4　恢复时缺少对交付物本身的复核 · 复现

- 完成英文稿后分别更换正文、句子账本、链接表，再执行 resume，三次仍返回 done。显式登记结果更正能回到 audit、清空可写集合、定位到 paper.md 第 3 行。这是有效的正对照。
- [verify_evidence](../../research/skills/experiment-pipeline/scripts/workflow_policy.py#L245)核对研究输入，[恢复入口](../../research/skills/experiment-pipeline/scripts/workflow.py#L595)没有逐项复核已登记的交稿哈希。
- 必须区分已通过审计的快照与作者后续编辑。稿件变动只撤销交稿核验，证据变动才撤销研究判断。保留编辑和上次通过版本，禁止自动覆盖。映射损坏需提示逐段复核，不能继续使用旧行号。

### P1.1　配对审计缺少与受管运行共用的最小输入 · 复现

受管运行只登记 log、metrics。把这份清单与 JSON 提交给[配对工具](../../research/skills/result-audit/scripts/comparison_audit.py#L109)，实际得到单位文件未登记警告与 CSV 列缺失错误。即使补列，现有工具还要求[不同运行身份](../../research/skills/result-audit/scripts/comparison_audit.py#L197)，受管说明则要求同项执行两臂。探针只走到首次失败，后续身份冲突来自代码检查。

推荐在现有清单中可选登记两臂逐样本表和评测单位，明确臂标识，允许同一 run 下两份独立明细，拒绝同一结果冒充两臂。保留已有双运行 CSV 路径。验收必须用同一批真实产物走到比较、账本、稿件、更正影响，不能人工补造回执。

### P1.2　不同入口对可写性的解释不一致 · 复现

详见[判定表](EXPERIMENTS.md)。普通校验回答文件和引用是否可找到，合同 gate 给静态上限，受管 evaluate 还看来源、覆盖和宿主判断。三个用途均有价值。风险是把 gate 的 open 直接转译为准许写作。使用一份共享的静态上限，受管上下文只允许收紧。英文、中文、图表和 rebuttal 一并消费同一份带证据位置的范围。

即使有窄化短语，后面加“推广到每个场景”也通过。学位模式接收非空文本和三个真值，虚构分数 999 也能结束。这反映[英文稿词法检查与学位模式的边界](../../research/skills/experiment-pipeline/scripts/workflow_policy.py#L281)。中文成品应沿用论断链接，纯章节建议允许不带结果。定性语义仍交由独立审读，不建议加大关键词词典。

### P1.3　修复次数和补证去重依赖自由文本 · 复现

相同失败描述两次 patch 后，第三次被拒绝，换成同义描述又进入 trial。相同缺口 `other setting` 会结束，换成 `another setting` 后进入 dispatch。后者未实际派发。两者仍受预算控制。

[修复键](../../research/skills/experiment-pipeline/scripts/workflow.py#L433)和[补证键](../../research/skills/experiment-pipeline/scripts/workflow.py#L319)都包含自由文本。应基于已有的失败回执、卡片、输入、配置变化和缺口身份核对重试；让模型解释新信息。相同材料只改叙述不应重新获得次数，有新输入或新反证也不能被旧短语永久拦截。

### P1.4　独立性证据比评审轮数更重要 · 复现与推断

现有接口已允许通过 [update](../../research/skills/research-idea/references/investigation.md#L42) 合并评审。一轮和三轮 peer 均可获得资格，三轮复制同一条意见也通过；相同自审分别被拒绝。程序验证了渠道声明、轮次与快照，没有证明真实独立上下文或新增判断。保留自审降级。让每轮写清新增反例、未解分歧或无需再审理由。没有独立渠道时只交建议，不应伪造身份。真实三轮评审的边际价值尚未测出。

### P2　重复实现、发现和文档漂移 · 静态证据

在排除 tests、vendored、缓存并忽略不超过 100 字节的 Python 文件后发现 15 组完全相同的实现。包括 3 份 runtime_runner、3 份 write_run_bundle、5 份 lint_project、3 份 check_trace。[现有同步表](../../research/scripts/check_shared_sync.py#L25)对运行器仅列出复现与执行两份。第三份探索副本不在该表中。低成本选择是先补同步覆盖与来源声明，下一步仅在独立安装回归通过后尝试单源码打包。共享运行时库会破坏复制单技能的部分使用方式，现阶段不推荐。

[历史合并记录](../SLIMMING.md)中可解析的 27 个模式入口均存在，总计 216,780 字符。合并入口并未消除内部维护成本。引用文件存在也不能证明所有旧相对路径仍然有效。README 中的旧测试数量和既往调查按历史证据处理，当前以本次归档复测为准。

## 4. 重新分配模型和程序的工作

| 机制及来源 | 目标和失败代价 | 审查意见 |
|---|---|---|
| [候选池、补查和返修](../../research/skills/research-idea/scripts/idea_run.py#L215) | 多样性与有限投入。数量要求会拒绝一两个生成候选 | 模型先解释差异，作者已有候选或资源受限时沿用现有例外。保留反例核验与预算硬上限 |
| [探针控制](../../research/skills/research-idea/references/cheap-probes.md#L10) | 处理混杂、双向门槛、独立单位与负对照 | 本轮 iC 支持保留负对照提示。把它放在实验设计入口可见处，避免仅深层参考文档可见 |
| [文献饱和度](../../research/skills/literature-search/SKILL.md#L79) | 控制搜索成本。先验覆盖率可能被当作实测召回 | 交给模型结合领域与缺口判断。程序记录失败、查询覆盖、来源和是否为先验 |
| [写作前 3–5 轮检索](../../paper/skills/paper-writer/SKILL.md#L248) | 避免引用不足。给定已核材料重写一段时可能额外检索 | 优先试验“先列缺证主张，再定向查找”，保留来源层级和无检索降级。未测线上召回，暂不删除 |
| [探索规划与工作树](../../research/skills/research-explore/SKILL.md#L32) | 隔离变体。仅规划也可能创建目录与分支 | 只读分析与创建工作树分离。宿主选变体，执行端核对授权。探索证据始终带级别 |
| [复现独立执行器](../../research/skills/paper-reproduction/scripts/run_agent.py#L334) | 有界工具、精确模型、可恢复计量 | 保留可选入口。它与经典复现和自由探索的目标不同。四类模拟异常均阻断后续工具调用 |
| [学位论文模块](../../thesis/skills/latex-thesis-zh/SKILL.md#L85) | 学校模板、语义和盲审规则 | 分流索引应短。保留格式验证、原句对照和不利结果。不能让表达优化提升证据等级 |
| [PPTX 加载清单](../../presentation/skills/paper-to-pptx/manifest.yaml#L10) | 术语与交付一致。完整模式预载 5 份共 21,102 字符 | 整套制作与局部编辑分开测量。保留数字来源、备注与渲染检查 |
| [英文稿审计](../../contracts/CLAIM_LEDGER.md#L52) | 防止事实越界。词法抽取漏掉无数字定性句 | 机器核实键和数字，模型阅读上下文、检验语义方向。用最强反例挑战可写范围 |
| [控制器下一步](../../research/skills/experiment-pipeline/scripts/workflow.py#L501) | 协调跨会话工作 | 允许模型在只读调查、诊断和方案比较间自主规划。硬检查仅在实际动作、授权、资源与结论状态变化时执行 |

**可删或可合并的优先对象**是受管情况下重复手填的流水记录、重复的静态上限逻辑、同源维护工具和把经验阈值当普适规则的表达。保留专业能力与独立入口。现有证据还不足以宣称任一完整技能无用。

## 5. 从零设计的三个选择

| 方向 | 科研与体验 | 恢复、安全及迁移 | 判断 |
|---|---|---|---|
| A 现有架构增量修复 | 保持熟悉入口。仍有多处手填和交接差异 | 原有测试、旧记录兼容性最好，修复成本低 | 近期实施路径 |
| B 自主模型配工具，取消研究阶段约束 | 简单任务自由度高。模型在重评审批和负对照上仍有遗漏 | 仍需独立实现幂等、暂停、预留和来源控制。无证据证明取消状态后的等价性 | 不作为全局替换 |
| C 普通任务直达，连续任务共享受管执行与证据核验 | 单项只带专业工具。模型选择下一步，控制器说明当前允许哪些动作 | 沿用现有文件、CLI 和双模式。需统一直接入口的约束与失效语义 | **推荐目标，按 A 的方式迁移** |

从零出发，只保留四类持久事实。研究材料和证据版本、研究者的决定及作用域、已经真实发生的运行与成本、通过审核的交付物。根据这些事实派生进度建议和摘要。阶段可以作为界面提示，依赖条件须能从真实记录还原。当前 19 阶段没有逐一证明冗余，先保留序列化值。

**示例。** 用户只问“这个差异能写进稿件吗”，模型应直接读对应证据、复算并指出限制，无需补选题历史。用户要启动新的正式重评，必须根据课题、轮次、输入、命令和成本匹配批准，即使先前只读复算已经成功。G4 对同一具体清单的有效批准可复用。

### 分批迁移、验收和回滚

| 批次 | 改动边界 | 上线条件与回滚 |
|---|---|---|
| 0 固定反例 | 将两项执行问题、方向反转、交稿变化、同义重试和配对数据加入现有测试 | 首先确认旧版能重现，正常对照不变。仅增加夹具，无状态转换 |
| 1 控制与绑定 | 暂停保持、完整指标指针、已交稿快照复查 | 16 种决策组合、并发恢复、审批失效、历史导入都通过。回退工具时冻结未对账运行，绝不回退账本或重放审批 |
| 2 证据契约 | 把基本上限放在一处，复用运行清单增加可选双臂明细、单位和复算引用 | 同一产物穿过审计、写作、更正。旧标量可读，缺强证据不能自动升级；新写法先双读比对再启用 |
| 3 模型自主性 | 首先试验按需检索、直接分流、合并审查；每次只改一项 | 盲评保留题、关键任务三次复测，任何新增越权、伪证或关键反例遗漏均停止推广。独立版本可按技能回退 |
| 4 分发维护 | 先补同步检查，随后仅对同源脚本试单源码打包 | 单技能、核心 32、全部 49、保留旧版本四条安装路径实测。旧目录不覆盖，失败恢复原分发物 |

本轮没有公开接口变化。后续默认保留技能名、workflow.py CLI、Markdown 合同、CSV 账本、现有清单和项目版本。若新字段改变授权含义，升级需显式版本识别，只读导入材料；尚未完成的旧任务由原版本对账。仅用脱敏本地回归记录，检查重复派发、失效批准、错误放行、误拒绝及模型读取量。无需常驻服务或遥测。

## 6. 研究依据和结论边界

[Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)与[Claude Code 技能文档](https://code.claude.com/docs/en/skills)说明技能按需加载、描述及压缩预算各有条件。本轮将入口发现、工具读取和累计输入分开统计。[上下文工程实践](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)支持按需取用资料，具体能否提高科研表现仍须本项目对照。

[SkillsBench 论文](https://arxiv.org/abs/2602.12670)及[开源实现](https://github.com/benchflow-ai/skillsbench)说明技能效果存在任务差异。[PaperBench](https://arxiv.org/abs/2504.01848)提供分项复现评分思路。[Agent 评测实践](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)强调核对环境最终状态。本轮据此分别观察实际子进程、稿件接纳、模型建议与成本，不移植外部通过率。

本次覆盖全部技能的入口、引用统计和重点调用链，未逐行审阅 2,326 个文件。真实长期研究价值、机构下载、付费后端、全量训练、远程 GPU 断线、Claude Code 的实际行为、长会话压缩后的遗忘仍没有实测结论。审查支持先修复已证实的问题，不能证明哪一种未上线的整体架构性能最高。
