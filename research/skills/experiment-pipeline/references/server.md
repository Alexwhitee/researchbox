# 科研工作流操作指南

单独使用技能时不要求建课题。下文从已安装的 experiment-pipeline 目录运行 `python scripts/workflow.py 命令 --project 课题根目录`，带数据的命令从标准输入读取 JSON。

- `mode` 输入 `{"mode":"manual"}`、`{"mode":"default"}` 或 `{"mode":"auto"}`。允许附 `human_gates`。保留未决问题、余额及历史，转人工时暂停，切回自动后须明确 `resume`。
- `task` 传 `{"kind":"read","skill":"result-audit","files":["results/audit.md"]}`，按返回的技能指南只读副本并把结果保存到独立 output。进度查询直接用 `status`。
- 修改前 `task` 传 `{"kind":"code","skill":"experiment-run"}`。也支持 protocol、result、draft、batch。按返回的 takeover 执行该技能，先对账已启动作业，停止派发其余项。只在明确恢复后 `resume`。补实验仍需通过受管批次审批，禁止直接运行训练脚本。
- 原有状态可直接读取。`upgrade` 为旧状态创建升级前副本，再登记新版控制字段。
- 仓库安装器 `--verify` 只读检查指定包的模块、技能、模板及运行入口，按包报告版本摘要。升级先在新目录试装。

`reconcile` 仅对账，保留人工暂停。用 `status` 的 `delivery_type`、`target_met`、`termination_reason`、`remaining_work`、`quality_status` 和实际文件判定目标。普通 `change` 不可增加限额。操作者明确追加额度时，先暂停并结算活动批次，再调用 `authorize`，输入完整 limits、reason 及可选完整 scope。监督程序不得把模型建议转成操作者指令。

## 新建服务器任务

只在用户明确委托持续科研且具备固定费用的 Codex 使用权限时使用 `start`。从方向、目标和资源生成下列启动输入。`model_calls` 是调用次数上限，默认 100。按量付费且缺少外部硬限额时禁止启用。仅把可供模型阅读的材料放入工作目录，scope.materials 为额外的相对路径清单。不要存入密钥。

```bash
W="$HOME/.agents/skills/experiment-pipeline/scripts/workflow.py"
P="$HOME/research/project"
python "$W" doctor --project "$P"
python "$W" start --project "$P" <<'JSON'
{"goal":"核查已有排序方法的主要差异","publication":"英文综述准备材料","billing":"fixed","target":"survey","model_calls":8,"prepare_only":true}
JSON
python "$W" supervise --project "$P"
```

省略 `prepare_only` 会在前台开始运行。`--once` 只推进一次。已有空闲课题先切到 auto，再以 start 登记一次委托，沿用已有范围和目标。已登记的任务直接 supervise。自动服务只处理 auto，人工待决、暂停或停止会正常退出。显式 resume 后重新启动监督进程。不要使用定时 resume。

真实受管计算在 Linux 安装 bubblewrap，使用独立的无特权账号和受限工作目录。为 Codex 配置仅允许工作目录写入的运行环境，不启用额外写权限、外部连接器或不受信任的 hooks。用 scope.commands 和 scope.sources 列全可创建的代码和配置。原始输入只读，作业环境隔离且默认断网。检查远端已有授权，禁止自动创建 SSH 或租赁资源。

## 可选 systemd

按课题复制 `assets/researchbox.service` 到用户服务目录，更改路径、解释器和环境，确保与预览时一致。执行 `systemctl --user daemon-reload` 后再按需 `systemctl --user enable --now researchbox.service`。开机及注销接续要求用户服务管理器持续可用，由服务器管理员配置。查看 `journalctl --user -u researchbox.service`。停用前先用工作流 pause 和 reconcile 核实作业。安装技能不会注册服务。

## 选题与调整

新委托以 goal 原文锁定科学问题。先用 research-idea 建立 position 和 pool，同一问题最多依次尝试两个不同机制的候补。用 investigation 事件提交 decision 和检索材料。监督程序根据真实材料在三个独立临时上下文中发起只读 AI 质疑，核对事实锚点与回执后才能接收 eligible。无法独立审查时保留已有材料，禁止把自审写成同行评审。只有已获准的材料或检索途径可用，无法核验的文献不得用于填补证据。

有计算额度且从调查开始的实验委托按[基线、综述与候选排序](continuous-workflow.md)分别记录三步。先导否决时 trial 事件可附 `improvement` 的 method、cause、prediction，重新登记协议并保留旧批次。每个候选最多三次，禁止改变主指标、对照、方向或阈值。无可行改进时按原顺序使用候补。启动参数 backups、improvements、revisions 可分别收紧 2、3、3 的上限。G4 人工门优先于自动改进。

## 实验矩阵

新监督课题取得实验预算后在 plan 事件传 `matrix`，即按依赖顺序排列的 batch 对象数组，省略 id 和 event。每张卡用一个数据集、一个对照和一份配置，在同一批列全种子。每个主论断至少有一个 required 正式对照。给卡添加 `requirement`，取 required、conditional 或 optional。conditional 的 `when_success` 必须是已声明的依赖卡。条件未触发及 optional 默认不派发。不同适用条件分批。推荐一个 trial 批次，再依次 full。把所有程序和配置逐文件列入授权 sources 或 commands。输入路径、卡、命令和种子会核对。程序在审计后自动派发后续必做批次，消融还受主结果门控。证据不足需要新的卡时重新登记协议，不能在原矩阵内临时增删。

scope.queue_seconds 表示允许 GPU 作业从派发到领取的等待时间，绝对截止和每项 timeout_seconds 同时生效。scope.min_free_bytes 用作调度前磁盘余量检查。训练续跑仅适用于单任务批次。设置 max_steps 和对应命令参数，传入 `{checkpoint}`（首次为 none）和 `{output}`。脚本在输出目录保存 model.bin、rng.json 和最后写入的 checkpoint.json，其中 seed、step、data、source、model、rng 分别绑定种子、已完成步数、数据、代码快照、模型及随机状态的 SHA-256。恢复时校验版本、前进步数和文件，按完整新任务预留，不推断模型内部是否正确恢复。缺失回执须先对账。

## 可复算的统计协议

首版自动送审仅接受预先有界且使用独立配对单位的均值比较。其他研究设计可走独立审计、人工工作流或初稿目标。举例，已知分数在 0 至 1 之间，最小实际效应为 0.05，两项预设对照，protocol 中声明如下字段。

```json
{"statistics":{"method":"paired_bounded_mean","lower":0,"upper":1,"minimum":0.05,"alpha":0.05,"comparisons":2,"independence":"每个受试者一对观测，受试者独立，实验条件相同"}}
```

每个输入有唯一 unit_id。每个 metrics.json 除 split、seed、n、主指标及 baseline 均值外，提供 observations 数组，逐项含 unit_id、candidate、baseline。当前协议不允许丢弃、重复独立单位或事后排除。按独立单位先平均重复种子，按预登记比较数校正 Hoeffding 区间。只有下界达到实际效应阈值才支持主张，上界小于零为反向证据，其余为证据不足。独立性、方法适配性与对照公平性仍需审查。该方法不适用于无界指标或相关样本。区间与判定保存在 evidence_scope 的 metric 字段中。

## 从初稿到送审候选稿

新建完整论文委托 start 默认目标 review_ready，旧 init 和已有课题保留目标。显式指定 target=draft 可在原初稿门停止。初版自动送审适用于英文单文件 LaTeX、BibTeX、pdflatex、pdfinfo 和上述配对统计协议。安装 research 和 paper 包。已授权的最新刊会要求及每篇引用的含 DOI 原文文本放入 scope.materials，模板依赖放在项目 paper 下并逐项加入 materials。启动时固定哈希。无可核来源时不能放行。DOI 和摘录本地匹配并不能单独证明引用真实或规则为最新版本，仍须审读原文和日期。

用 main.tex 本身制作稿件账本。文内使用 `\cite{key}`，含摘要、引言、相关工作、方法、实验、讨论、局限与结论。用 `\input{tables/results.tex}` 和 `\input{figures/results.tex}` 嵌入由复算结果生成的表与效果图。正文放在主文件，sections 保存分节导出。draft 事件给出 venue_source 和 citations，后者按键列出 source、doi、quote，并保留原来的完整性、统计、引用及账本检查。真实编译在独立临时环境执行。

监督程序用四个独立只读上下文核验贡献、方法、复现、写作与合规。模拟审稿用 review-simulator 的问题账本和复审规则，按问题回到改稿、审计或实验设计。复审要求新的定位及原文引文。达返修上限仍有问题，或缺少材料时只交付已有成果。质量记录在 `outputs/experiment-pipeline/quality.json`。不会投稿、联系审稿人或代表作者声明真实同行评审。

## 运行与灾备

`status` 查询当前阶段、模式、等待作业、费用与剩余工作。`report` 生成交接、覆盖、统计、局限、资源和复现记录，`outputs/experiment-pipeline/delivery.json` 列出绑定的材料。`.researchbox/history` 保存版本流水，关键状态还会在 checkpoints 写带校验和的状态副本。单独的状态文件不含全部数据，不能直接覆盖线上状态。队列状态未知时不要清零余额或重复提交。

完整备份在作业结算且没有未用授权时执行。不要把凭据放入课题目录。该接口只适用于没有链接工作树的专用课题目录，忽略隐藏文件和常见密钥文件。Git 仓库及关联工作树请在同一时间点另做文件系统快照。

```bash
printf '%s\n' '{"path":"/srv/backups/study-001"}' | python "$W" backup --project "$P" > /srv/backups/study-001.json
```

将返回的摘要和身份信息另存到可信位置。升级先停止服务、备份项目和旧技能，在新目录执行安装和核验。回退时保持课题和技能版本匹配。恢复前确认没有存活作业，保持原位置不存在，保留现场副本。在原路径执行以下命令。

```bash
python "$W" restore --project "$P" < /srv/backups/study-001.json
python "$W" status --project "$P"
```

原路径绑定也用于核验回执中的绝对命令。恢复活动课题后保持暂停，先对照备份后的资源账单、实验及未决任务，再决定是否明确恢复。已停止的课题保持停止。默认不发外部通知。

## 授权检索和服务账户

只有需要联网检索并获准向 Crossref 提交指定查询时，在 scope.literature_queries 中登记 5 至 25 条公开查询。控制器调用已有 literature-search 检索程序，限制每条 20 条结果及总量 100 条，禁止自动换源。查询包固定在 ideas 下的 authorized-search，调查阶段须复用其清单。默认不联网检索。仍需可授权的正文材料和引文网络，摘要不能代替最接近工作的正文。普通文献技能继续支持原有独立调用。

监督程序要求 Codex 支持 `--ignore-user-config`，避免继承个人连接器和 hooks。若认证报告为 API key 或设置了 OPENAI_API_KEY，停止自动委托。固定费用由操作者在启动时确认，调用预算按 Codex 进程次数计，无法核算单次会话内部的 token 或供应商账单。环境核查失败会保留失败项并暂停。不要把未脱敏的外部服务配置、凭据或非公开原始数据放入模型可读目录。始终使用专用账户及目录。

为送审任务准备资料时，将未修改的引文网络 JSON、已有检索包的 manifest.json 及其引用文件放在 ideas 目录下并加入 scope.materials。通过控制器检索时可省略已有检索包。正文可用预先核验的事实包，也可提供 UTF-8 原文文件，由生成的事实包同时绑定原文 SHA-256 和可定位摘录。只提供研究方向而没有这些证据且无法取得时，交付缺口和已完成材料，禁止自行补造来源。
