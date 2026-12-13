# 连续科研流程

## 宿主如何工作

用户交代研究目标即可。宿主把明确要求翻译成下面的事件，自行执行脚本和所需技能，不让作者填写 JSON。先读 `status`，按 `next` 完成一个动作再读返回值。收到有效授权就继续，直到 `finished`、`paused`、`stopped`、待人工决定或需要接续正在运行的任务。只有 `pending_decision` 非空时才问对应问题。输入不足先查项目，自动模式不能解决时用 `record` 的 `blocked` 事件说明原因及重启条件。发现执行状态未知时只对账和交接，不发同一任务。

从本技能目录调用 `python scripts/workflow.py <命令> --project <课题根目录>`，在标准输入传一个 JSON 对象。`status`、`resume`、`report`、`pause`、`stop` 和 `dispatch` 不需标准输入。相对路径从课题根目录解析。读写事件带上最近一次返回的 `revision`，发生冲突先刷新。每个 skill 只读当前需要的产物，不把日志全部塞回聊天。

## 启动

新课题先运行 `workflow.py layout-init`，已有课题可用 `workflow.py layout-check` 查看兼容提示与新产物建议路径。命令、默认目录与人工登记方法见[科研课题目录与命名](project-layout.md)。以下事件仍可显式传递任意通过校验的课题相对路径。

`init` 示例

```json
{"goal":"验证查询排序改进","mode":"default","target":"auto","paper":"paper","limits":{"wall_seconds":7200},"scope":{"implement":true,"worktree":true,"data":["data/splits/validation.json","data/splits/test.json"],"commands":["eval/evaluate.py"],"forbid":["setup"]}}
```

- `mode` 为 `default`、`manual` 或 `auto`。具体要求用 `human_gates` 数组覆盖，例如全自动但正式实验问我就传 `["G3"]`。既有课题保持原设置。只比较、快评、诊断、画图等单项请求直接交原技能。
- `target` 可为 `survey`、`ideas`、`plan`、`implementation`、`pilot`、`analysis`、`draft` 或 `auto`，到指定终点停。`paper` 沿用已有目标，默认为 `paper`，学位论文用 `thesis`。
- 只记录已知获准的范围。宿主在授权目录内确定预期脚本名和数据路径，脚本可稍后创建。新增权限须来自用户。只用脱敏引用。响应时一行说明目标、确认点、上限和禁止项，随后直接调查。
- 允许按 idea 隔离时设置 `scope.worktree:true`。可在 `init` 指定 `base_commit`。缺省基线为首次登记工作区时的 Git HEAD，后续独立 idea 复用该 commit。
- 已有研究材料可用 `import_contract` 指向已核实的论文合同，有历史正式结果再加 `manifests` 路径数组。只分析无法核实的历史材料可设 `audit_only:true`，交接限制及缺项。历史材料不会授予新运行权限。

## 先确定基线，再筛选方法

从调查阶段开始、有正数计算时限的服务器实验委托默认采用以下步骤。宿主用 `init` 管理新实验时可加 `"baseline_first":true`。已有监督记录沿用原协议。外层阶段保持 `survey`，逐步读取 `status.next` 和 `discovery`，每次提交一个事件。缺材料时说明具体缺口，禁止编造检索或复现记录。

1. `baseline` 用可追溯的论文或实现确定强对照。记录拟检验的失败模式，区分公开分数、复现计划和已核验的运行。可用 `paper-reproduction` 检查上游环境、版本、输入与分数差异。
2. `synthesis` 先在 ideas 执行 research-idea 的 init 和 position。复用已初始化的调查。检索领域综述和最近的原论文，按机制比较最简单替代解释与研究缺口。在报告中写明基线原名、最近工作和综述的 R 编号。每个编号都要在 position.facts 中有来源。综述身份和论据含义由研究者复核。
3. `pool` 复用已有 position，运行 idea_run 的 pool。按新意、可证伪性、影响和成本排序。为每个 ID 给出反例、最小对照、花费与淘汰标准。示例只展示一行，实际须覆盖全部有效候选。

```json
{"event":"baseline","baseline":"TODO ledger","source":"https://github.com/genglinliu/PMBench","task":"提醒时机","metric":"set_f1","failure":"改期后仍选择旧动作","reproduction":"锁定 v9、同一模型和查询预算复跑"}
```

```json
{"event":"synthesis","idea_dir":"ideas","report":"literature/survey.md","survey_refs":["R2"]}
```

```json
{"event":"pool","idea_dir":"ideas","order":["I1"],"reason":"可以用成对样本区别两种解释","assessment":{"I1":{"gap":"旧触发条件仍有效","counterexample":"简单退役即可","probe":"保持触发信号，改变修订历史","cost":"一次 CPU 先导","stop":"相同召回下没有减少误报"}}}
```

计划沿用基线名和指标。每轮用一张 required 的 trial 或 pilot 卡列全种子，各主论断至少有一个与该基线的必做正式对照。以第一次审查通过完整性检查的先导输出固定开发集、划分、种子、各种子样本数和基线分数，见 `status.development`。它检查跨轮一致性，独立复现仍需运行凭证。已登记固定评测时给开发批次加 `comparison:true`。训练随机性较大的对照应先固定推理输出和评分器。先导否决后才按有界预算迭代方法或换候补，独立集不足以支持主张时按原方案补证或交付局限。保留负结果。

## 调查和设计

以下均为 `record` 输入。科学判断由宿主根据实际证据提交，不从示例复制。

1. 用 `research-idea` 完成定位和候选池。只做调查时提交 `{"event":"survey","report":"literature/survey.md"}`。否则提交 `{"event":"pool","idea_dir":"ideas","order":["I2","I1"],"reason":"现有验证样本能区分两种解释"}`。顺序包含全部可选项。决定生效后只深入 `selected_idea`，配合 `idea_run.py` 查新、审查和返修。未选项暂存。选中项失效用 `fallback` 加 `reason`。有资格后提交 `{"event":"eligible","report":"ideas/idea-report.md"}`，校验完整报告和选题记录。未通过时不得伪造审查。
2. 英文用 `tech-paper-template`，学位论文用 `thesis-pipeline`，只填论文合同。用合同工具 `claims` 生成原有论断表，`experiment-plan` 编制实验卡。先导和正式各用独立卡，新补跑也分配新编号。计划卡保留草稿即可，执行快照会关联决定和实际依赖。首版受管运行用 JSON，草稿也应有完整实验设计及终止条件。
3. 盘点资源文件是 JSON 数组，每项填 `name`、`use`、`state`（`verified`、`unverified`、`unavailable`、`unknown`）、`required` 和 `allowed` 两个布尔值。注明影响和替代方案。`required` 针对实施和试跑，正式独立集另在 G3 核查。
4. 试跑之前登记协议。`min_delta` 和 `stop_delta` 均按向好方向计算。示例仅示范输入结构。

```json
{"event":"plan","contract":"paper/paper-contract.md","plan":"experiments/experiment-cards.json","inventory":"experiments/inventory.json","protocol":{"baseline":"同预算的现有系统","metric":"score","unit":"每条查询的百分点","direction":"higher","min_delta":1,"stop_delta":0,"rationale":"按使用方最小收益确定","uncertainty":"查询级配对区间","alternative":"更多索引资源","inconclusive":"只追加一组独立验证查询"}}
```

默认把正式论断当作主指标相对基线的改善。程序按 `direction` 复算正式差值，必须严格向好，不套用先导门槛。如合同另有可检验的非比较性论断，在试跑前通过 `protocol.formal` 按论断编号登记。例如 `{"C2":{"metric":"gain_upper_95","test":"at_most","limit":0.2}}` 要求卡中已有该指标，且单份正式产物的收益上界不超过 0.2。另支持 `at_least`。使用 `estimate` 时交接报告保留指标原值及出处，不会把合同原句标成已证实，也不会据此批准成文。区间算法、精度和判据与合同是否一致仍需审读，不能平均各个种子的置信上界。判据变化须重新登记协议，禁止在分析时改阈值。

## 实施和执行

进入 `implement` 后，已获隔离授权时先运行 `python scripts/workflow.py workspace --project <课题根目录>`。在返回的 `workspace.source_path` 中修改代码和配置，相对路径以课题根目录为准。课题命令仍从课题根目录执行。工作区重复调用可复用；源文件列表仍用课题原来的相对路径。计划明确基于另一 idea 时，`plan` 附 `"depends_on":{"idea_id":"I1","commit":"<已登记分支上的 commit>"}`。

用 `check` 传 `{"action":"implement"}` 核对实施条件。搭环境、修复分别检查 `setup`、`repair`。先读现有基线，保持原始数据和检查点不变。完成后 `record` 传 `{"event":"implementation"}`。历史课题启用隔离时，先结清活动批次，再通过 `change` 的 `kind:"resources"`、`invalidate_trial:true` 和更新后的作用域重做计划。

作者在 G1 可同时批准 `"backups":["I2","I3"]` 和 `"fallback_budget":{"wall_seconds":600,"gpu_seconds":300}`。先导明确拒绝后按顺序进入候补调查与规划。候补试跑同时扣课题余额与候补共享额度，正式批次沿用原审批。异常、证据不足或额度不够时暂停。切回已登记的 idea 用 `record` 传 `{"event":"switch_idea","idea_id":"I1","reason":"复查原方案"}`。返回其他候选池时传 `status` 中的稳定 `idea_key` 作为 `idea_id`。从 `status` 查看原工作区和历史运行记录，再做选题与计划复核。

### 跨 idea 的固定评测

首次比较前，用 `record` 登记课题级评测。评测脚本、计算指标的辅助代码和配置从课题根目录读取，候选实现从 idea 工作目录读取。把所有负责评测的源文件列入 `evaluator_sources`，其余候选源文件照常列在批次的 `sources`。所有固定评测源文件也要出现在批次的 `sources` 里。

```json
{"event":"comparison","reason":"冻结候选共用的验证评测","data":"data/splits/validation.json","split":"validation","baseline":"eval/baseline-scores.json","evaluator_sources":["eval/evaluate.py"],"argv":["python","eval/evaluate.py","--data","{data}","--out","{metrics}","--seed","{seed}","--split","{split}"],"metric":"score","direction":"higher","unit":"points per query"}
```

`eval/baseline-scores.json` 记录同一评测真实跑出的基线，例如 `{"runs":[{"seed":0,"n":100,"score":0.42}]}`。每个 seed 一行，可用 `evaluation_units` 指定带 `unit_id` 的样本清单。需要入榜的 `trial` 或 `pilot` 批次传 `"comparison":true`，使用一张实验卡，完整复用固定的验证集、命令和 seed。每个结果的 `baseline` 和 `n` 必须与该 seed 的基线一致。

通过试跑复核后，`status.comparison_rankings` 按版本展示各 idea 最近一次有效结果，按 seed 算术平均后的方向性提升排序。普通诊断批次可继续使用各自的评测。要更新固定评测，先进入重新规划阶段，再用 `replace:true` 登记新版本，旧版本结果保留在原榜单中。

`record` 一个批次。以下例子用同一次小运行独立检查工程和可行性。

```json
{"event":"batch","kind":"trial","id":"B1","sources":["eval/evaluate.py","configs/model.json"],"data":"data/splits/validation.json","split":"validation","jobs":[{"card_id":"E0001","seed":0,"timeout_seconds":60,"argv":["python","eval/evaluate.py","--config","configs/model.json","--data","{data}","--out","{metrics}","--seed","{seed}","--split","{split}"]}]}
```

- `kind` 可用 `trial` 或分开 `smoke`、`pilot`。正式用 `full`，补跑用 `supplement`。正式还要传 `independent:true` 和独立数据文件。全量前应先核对评测单位与选择数据不重叠，文件哈希不同本身不能证明独立。
- 普通批次可在先导和正式批次的顶层传 `evaluation_units`，指向授权范围内有唯一 `unit_id` 列的 CSV，清单随批次冻结。输入 CSV 或 JSON 对象数组可直接提供唯一非空的 `unit_id`。正式数据与历轮成功选择数据的已知标识有交集时禁止派发。带标识的选择批次会在 `runs/_batches/<批次>/selection.sha256` 保存逐标识摘要，原路径被后续轮次复用时仍能检查交集。样本清单和摘要都按课题数据保护。所有 JSON 均按字符串外去空白后的内容比较，16 MiB 以内额外比较排序键后的摘要。大文件的键重排、数值改写、重新编码仍需样本核对。流式对象数组按记录解码，单条未完整解码的缓存超过 16 MiB 时停止并报告错误。无法完整比对时，分析事件的对应检查须同时给出 `independence_basis` 和 `independence_limitations`，阐明独立性依据和未验证范围，否则禁止正式论断。人工说明不能覆盖已知重复。更换编码前须先映射到同一套原始标识。
- 执行入口接受明确列出的 Python 脚本。复杂训练命令用本轮受审的 Python 入口封装，列全实际参与的源文件和配置。按快照根目录解析相对路径。每个种子一项，配对比较在同一项内执行基线和候选，保证相同评测单位。有确定性免种子理由时省略种子及其参数。`{output}` 可指本次运行目录。模板占位符必须独占一个参数。
- `{metrics}` 写入新 JSON，例 `{"score":42.1,"baseline":40.0,"n":2000,"split":"validation","seed":0}`。包含所有卡片指标的有限数值、真实样本量、划分和种子。先导和默认正式比较必须给同单位的 `baseline`，按协议方向比较。保存可复算的原始数据。卡片 `completion_contract.min_samples` 指定最少样本。训练短跑用 `completion_contract.max_steps` 约束，实际命令传同值 `--max-steps`，指标中记录实际正整数 `completed_steps`。超过上限即失败。
- 等待时不排队。只有返回 `dispatch` 才执行 `python scripts/workflow.py dispatch --project <目录> --batch B1`。可加 `--revision`。本地按序执行，单 Linux GPU 主机用严格队列。任务异常先查 `resume`，禁止绕过受管入口。
- 在 `verify` 阶段重读输出后独立判定。`record` 示例为 `{"event":"trial","real_input":true,"recomputed":true,"split_verified":true,"no_leakage":true,"fair":true,"uncertainty":"实际区间","failures":"实际失败样本","alternative":"已控制的混杂因素","verdict":"support","reason":"达到预设条件"}`。`reject` 表示不支持，`inconclusive` 表示存疑，可用 `probe` 写明一次有限追加验证。没有真实依据的项目不能填真。冒烟与先导全部标记为探索证据。

### 单次运行的配对比较

需要逐单位复算时，在正式 `jobs` 的对应项加入 `paired` 对象。列表路径应在 `scope.data` 内，审批前冻结。示例使用准确率，两个汇总数均采用 0 到 1 的比例。

```json
{"paired":{"metric":"accuracy","evaluation_units":"data/splits/test-units.csv","selection_sets":[{"split":"validation","units":"data/splits/validation-units.csv"}],"controls":{"dataset_version":"v1","metric_definition":"exact match","tuning_budget":0}}}
```

- 清单使用真实 `unit_id`，列全参与模型、配置与阈值选择的数据。两份输出放在 `{metrics}` 同目录，命名为 `baseline.csv` 和 `candidate.csv`，列为 `unit_id,split,value`。每组每个单位一行。汇总 JSON 同时给出主指标、baseline、n、split 与 seed。
- 在课题根目录用 result-audit 的 `audit_scan.py compare <该项的 run_manifest.json> --root . --out results/paired-comparison.json`。中位数模式及控制字段见 result-audit 的 `references/paired-comparison.md`。账本引用 `results/paired-comparison.json#delta_percentage_points` 或 `results/paired-comparison.json#candidate_over_baseline` 等正式复算值。受管分析会再运行一次比较，禁止绕过配对报告直接引用汇总 JSON。

## 分析和写作

- `audit` 阶段先对账，用 `result-audit` 重算，检查失败、种子、异常、控制、独立性及混杂，再用 `result-to-claim` 形成账本。指向正式运行的标量键，如 `runs/E0002/运行编号/metrics.json#score`。多种子均值可在该论断的检查中传 `mean_of`，值为正式原始指标文件路径数组，使用相同指标键。按任务列出最强反证、最窄贡献、代价和恢复条件。
- `record` 示例为 `{"event":"analysis","audit":"results/audit.md","ledger":"results/claim-ledger.csv","summary":"一页结论与缺口","checks":{"C1":{"recomputed":true,"fair":true,"independent":true,"independence_basis":"采集批次互斥，有独立留出记录","independence_limitations":"未公开逐样本标识","uncertainty":true,"alternatives":true,"minimum_met":true,"valuable":true}}}`。完整性为 `warn` 时在账本 `reason` 写清影响和解决依据。其他账本警告在对应的检查中说明 `warning_resolution`。必要时给 `supplement`，内容为上述补跑批次加 `same_method:true`、`new_information:true` 和 `gap` 对象，填 `claim_id`、`missing`、`changes_if`。只提最小且能改变判断的批次。同轮、同论断、同一输入内容和同一命令已成功运行时，改缺口描述、卡号或种子都不能获得相同的补跑。
- 同一论断的正式批次和补跑一起审查。若方向冲突或旧配对证据未获核验，只能在保留反例的同时提交 `partial`、有实质限缩的 `revision` 以及 `checks.C1.coverage_limit` 中的排除或适用范围说明。不得用跨设置平均值掩盖失败。
- 交稿时自有实验句中的数字要和来源、统计量及单位一致。建议写清基线、候选值和变化量，例如 `R increases score from 1 to 4 by 3 points.`。准确率等取值为 0 到 1 的指标在协议中声明 `"scale":"fraction"`。从 60% 到 75% 是 15 个百分点，相对提高 25%。核验器支持常用数值、比值、百分比与百分点表述，复杂公式及定性语义仍须审读。
- 只有 `write` 时以 `check` 传 `{"action":"write"}`，再按 `writable` 交接。英文交 `paper-pipeline` 和 `paper-writer`，学位论文只交论证安排、证据和作者已有稿件的修订建议。运行 `integrity-audit`，核实引用与统计，保留失败与局限。完成后 `record` 传 `{"event":"draft","draft":"paper/paper.md","ms_ledger":"paper/manuscript-ledger.csv","links":"paper/claim-links.csv","integrity_checked":true,"citations_checked":true,"statistics_checked":true}`。学位论文可省稿件账本与链接。英文稿件的结果句要绑定同一个源文件、指标键和行号。限缩句完整沿用已通过的措辞，不能追加更强结论。
- 无法达成下一步时，`record` 传 `{"event":"blocked","reason":"已完成部分、具体原因及恢复条件"}`，保留证据。`report` 可重建 `outputs/experiment-pipeline/handoff.md`。仅交本地成果，禁止投稿或代替作者签名。
- 账本 `claim` 保留合同原句，限缩用 `revision`。多种子记录须覆盖实际声明的全部种子。部分失败只在 `restricted` 且提供 `coverage_limit` 时保留窄化论断。英文稿件账本使用 `integrity_tools.py extract` 的完整列，填写证据、阅读范围、原句和行号，原始材料路径从课题根目录解析。登记时重跑提取、完整性校验与链接检查。脚本未识别的定性结果仍由宿主逐句审核。可在交稿时传入 `visual_links` 指向含 `claim_ref,artifact,location` 的图表映射。更正结果后 `impact_locations` 会标明受影响的位置。

### 受管证据范围

`status`、`report` 和写作检查提供 `evidence_scope`。核对 `scope=managed`、`valid=true`、`evidence_version=3`、项目 ID、轮次和 revision。每条论断列出 `metric`、`coverage`、`independence`、`sources`、`limitations` 和 `reasons`。使用 `open` 的原句和 `restricted` 的限缩句，保留失败与反例。`blocked` 只作明确标注的观察或局限，`untested` 只作问题。写作仍需通过写作检查。

`report` 同步刷新 `outputs/experiment-pipeline/evidence-scope.json` 和 `handoff.md`。交付之前重新查询工作流，导出文件只能用于交接。校验失败或旧版本须先恢复与重审。没有受管状态的单次任务保持原入口。

## 暂停、修复与更正

- 暂停期间可登记变更，只有 `resume` 能恢复。变更导致失效的授权需按新范围重新取得。
- 实现失败后 `repair` 的额度按选题、合同、批次类型和失败论断集合累计。先做至多两次 patch，只有两次后且代码为生成物才可做至多两次 rebuild。改写 issue 不重置额度。
- 交付文件变更时 `status` 提示 `recovery_required`。运行 `resume` 后，纯稿件或映射变动返回 write，保留编辑及上次交付引用。研究证据变动返回 audit。合同变动或丢失会撤销旧可写范围，恢复原合同后再 `resume`，或明确变更协议重做计划。旧版未经过本轮证据核验的可写结论需重新分析，旧配对报告需从原始规格重算。历史清单无法证明预定方向时只作分析交接，不继承执行权限。
