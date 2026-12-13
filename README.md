# ResearchBox

[项目网站 · 使用手册与技能目录](https://researchbox.pages.dev/)

从一个研究问题出发，调查前作、选择方向、验证可行性、执行实验，再根据证据写初稿、补实验或交分析报告。适用于 Codex 与 Claude Code。

> 从这份失败日志出发，帮我推进一个完整课题。只用我提供的本地数据，CPU 共两小时，不付费。

**默认只问两次**，初筛后选方向，冒烟和小规模对照均通过后决定是否跑全量。也可以说“四处都问”，增加实施前核对资源和结果分析后决定下一步，或只保留任意几个节点。单独提问、读论文、诊断或画图仍按要求交付。

**全自动**可说“全自动完成课题，只用本地 CPU 两小时，禁止外发”。没有运行额度时只调查和设计。证据够就交本地可编辑初稿，有明确缺口且授权和预算允许才补证，否则交分析报告。学位论文提供论证和修订支持。不会自动投稿。

**基线与选题**。有计算额度的新服务器实验委托会先记录强基线、来源和复现方案，再用综述和近期原论文定位缺口，逐项比较候选的反例、成本与淘汰条件。开发集先导失败时，在同一基线下改进或换候补。正式检验保留独立数据。用 `status.next` 查看当前步骤，`report` 查看排序依据。详见[事件示例](research/skills/experiment-pipeline/references/continuous-workflow.md)。

**服务器持续运行（实验性）**。明确委托后，单机 Linux 可使用可选的 Codex 监督程序和用户级 systemd 服务。新建完整论文委托默认尝试交付经核验的送审候选稿，支持独立只读分析、暂停修改和显式恢复。首版有统计、材料与隔离环境限制，尚未通过真实服务器验收。参见[运行指南](research/skills/experiment-pipeline/references/server.md)和[审阅问题跟踪](docs/AUTONOMOUS_RESEARCH_TRACKING.md)。

**恢复与核验**。在同一目录说“接着做，先核对上次结果和余额”。查看 `PIPELINE.md` 的决定、运行清单和 `claim-ledger.csv` 的逐条证据。没有启用监督服务时，宿主退出后跨阶段工作待续接，已提交的持久队列按原约束运行。

推荐安装实验与英文论文组合，共 32 个技能。需要图表或中文学位论文时再选相应包。

```bash
python scripts/install.py --agent codex --pack router --pack research --pack paper
```

详见[离线科研演练](docs/walkthrough/CONTINUOUS_RESEARCH.md)。当前受管执行使用有界 Python 入口和 JSON 指标。单机 GPU 队列需在已有授权的 Linux 主机上配置，真实 GPU、付费服务与长期无人值守表现尚未验证。

技能集合按个人科研使用维护。来源与许可证登记见 [LICENSES.md](./LICENSES.md)，上手流程见 [使用手册](./docs/USER_GUIDE.md)。

整套共 **49 个 skill、5 个 skill 包**，按"一条证据链 + 两条写作链 + 一个共享工具层 + 一个顶层入口"组织。不知道用哪个时，先说一句"用 `research-router`"，它只回答"现在该进哪条链"，再由那条链自己的入口继续分流。

```text
research-router                 不确定进哪条链时用
experiment-pipeline             实验与文献（E 链入口）
paper-pipeline                  英文期刊 / 会议论文（P 链入口）
thesis-pipeline                 中文硕博学位论文（T 链入口）
presentation-pipeline           图、幻灯片、海报（F 层入口）
```

大多数时候不必逐个记 skill 名：每条链的入口会检测你处在哪个阶段，指出该用哪一个 skill，并检查进入该阶段的前置条件。

---

## 目录

1. [这套项目解决什么问题](#purpose)
2. [快速开始](#quick-start)
3. [先理解几个概念](#concepts)
4. [所有 skill 的职责](#skills)
5. [各条链如何协作](#flow)
6. [目录结构与命名约定](#layout)
7. [维护与检查](#maintain)
8. [精简与重排的历史](#history)
9. [已知限制](#limits)
10. [文档导航与许可](#docs)

<a id="purpose"></a>

## 1. 这套项目解决什么问题

AI 辅助科研的麻烦通常出在步骤之间：实验跑完了但没人审过数字，论文里的结论比实验证据说得更满，引用是模型编的，改完稿不知道有没有悄悄改了原意，换个会话就不知道做到哪了。

这套 skills 把这些衔接点变成明确的规则和可检查的交接物：

| 常见问题 | 这里的处理方式 |
|---|---|
| 实验结果没审就当结论写 | `result-audit` 先审来源、归一化和基线公平性，`result-to-claim` 再逐条论断判定 yes / partial / no，并要求证据指向原始输出 |
| 论文句子比证据说得更强 | 论断账本里没有 yes / partial 的论断不下发写作；`check-links` 检查稿件句子不得强于账本判定 |
| 引用是编的，或和正文对不上 | `citation-checker` 到公开学术库核对存在性，并判断被引文献是否真的支持那句话；查不到就标"未验证"，不会悄悄消失 |
| 润色悄悄改了原意 | `paper-polish` 的内容锁脚本比对前后两版的数字、引用、交叉引用、术语和断言强度 |
| 英文和中文论文混着做 | 分成两条链：语言、格式工具、审查、回复、收尾整条工具链都不同，互不路由 |
| 实验有授权门（GPU、远程、长任务） | 实验单独成链，有自己的实验卡批准、启动验证和 manifest |
| 一次性脚本和说明散落各处 | 每个 skill 自带 `scripts/`、`references/`、测试和来源记录，统一规范，并由 lint 检查 |

这些机制提高的是**可追溯性**，不会自动保证选题有价值、实验设计充分或评审判断正确。脚本负责能确定的部分，学术判断仍由作者做；所有 skill 都遵守同一套保真规则（不编造数据、引用和结果；可能改变科学含义的修改必须标出，不静默；模拟评审的分数只是诊断，不是录用预测；会议规则每年变，只写当时所知并指向官方来源；作者拍板，skill 只建议和审计，不代投稿）。规则全文见 [contracts/FIDELITY.md](./contracts/FIDELITY.md)。

<a id="quick-start"></a>

## 2. 快速开始

### 2.1 安装

每个 skill 是一个自包含的文件夹（`SKILL.md`、`references/`、`scripts/`、`agents/openai.yaml` 等）。把需要的 skill 复制到 agent 的 skills 目录即可。skill 之间按名称互相路由，所以**同一条链的 skill 建议整包装**。

约定的目录：Claude Code 为 `~/.claude/skills/<skill>/`，Codex 等支持共享目录的宿主为 `~/.agents/skills/<skill>/`。

在仓库根目录执行，macOS、Linux 和 PowerShell 使用相同命令。

```bash
python scripts/install.py --list
python scripts/install.py --agent codex
python scripts/install.py --agent claude
```

按实际使用的 Agent 选择一条安装命令。安装器创建目标目录，并保留已有同名技能。可重复传入 `--pack` 选择包，或用 `--skills-dir` 指定项目级目录。实验包会携带合同检查工具，安装后可独立使用。旧版同名目录不会自动升级。关键工作流脚本有差异时安装器会警告并保留原文件。自动化安装可添加 `--strict-compat`，在复制前检查所选包的已有目录，关键脚本缺失或不同则以非零状态退出。

只做英文论文时，装 `router`、`paper`、`research` 三个包，加 `presentation`（要图和汇报时）；只做学位论文，装 `router`、`thesis`、`research`、`presentation`。

依赖：Python 3.9+（`paper-reproduction` 的编排脚本需要 3.11+）。多数脚本只用标准库；个别 skill 的 `requirements.txt` 列了额外依赖（例如 `python-pptx`、`PyMuPDF`），缺的时候脚本会提示。联网核验引用等操作只访问公开、免密钥的学术接口。

### 2.2 第一次使用

在 AI 会话里直接用自然语言，或点名 skill：

```text
用 research-router，我要把这学期的实验结果写成一篇 ACL 论文。
```

```text
用 experiment-plan，为这个 idea 起草实验计划，先把待证论断列出来。
```

```text
用 thesis-pipeline，我的硕士论文第三章写完了，下一步该做什么？
```

典型走法：

1. **有想法**：`research-idea`（想清楚科学问题和可证伪假设）→ 在英文论文链里用 `tech-paper-template` 填写思考模板，把贡献落成**论文合同**（待证论断 C1..Cn）。
2. **做实验**：`experiment-plan` 把合同的论断变成实验卡 → `experiment-run` 执行 → `result-audit` 审结果 → `result-to-claim` 写出**论断账本**。
3. **写论文**：`paper-writer` 或 `thesis-polish-zh` 等按账本写作；写作前用 gate 检查每条论断能写到什么程度。
4. **收尾**：投稿前 `pre-submission-reviewer`、`integrity-audit`、`venue-compliance`；收到评审后 `rebuttal-writer`；学位论文用 `thesis-reviewer`、`latex-thesis-zh`；汇报用 `presentation-pipeline`。

完整的端到端演练（合成数据、真实脚本）见 [docs/walkthrough/WALKTHROUGH.md](./docs/walkthrough/WALKTHROUGH.md)。

从选题开始可先看[最小辨别实验报告示例](./research/skills/research-idea/assets/example-report-investigated.md)和[选题到实验卡的离线演练与盲评](./docs/walkthrough/IDEA_EVALUATION.md)。

<a id="concepts"></a>

## 3. 先理解几个概念

| 概念 | 含义 |
|---|---|
| **链（chain）** | 一条完整的工作流及其全部 skill。E 实验证据链、P 英文论文链、T 中文学位论文链 |
| **层（layer）** | F 图与汇报层：被 P、T 按需调用，不自成一条论文流程 |
| **包（pack）** | 一条链或一层对应的目录（`research/`、`paper/`、`thesis/`、`presentation/`、`router/`），内含 `skills/` 和该包的维护脚本 |
| **入口 skill** | 每条链的 `*-pipeline`：检测当前阶段，指出该用的那一个 skill，检查前置条件 |
| **论文合同** | 论文要证明的论断清单 C1..Cn，由写作链产出，交给 E 链安排实验。格式见 [contracts/PAPER_CONTRACT.md](./contracts/PAPER_CONTRACT.md) |
| **论断账本** | 每个 Cn 的证据判定（yes / partial / no 及证据指针），由 E 链产出，只有 yes / partial 的论断可以下发给写作链。格式见 [contracts/CLAIM_LEDGER.md](./contracts/CLAIM_LEDGER.md) |
| **模式** | 一个 skill 里折叠进来的另一种用法，入口在它的 `references/` 下。例如 `paper-writer` 有引言模式，`citation-checker` 有 `.bib` 审计模式 |

三条链之间**只通过两样东西交接**：论文合同和论断账本。这是整套设计最关键的一条约束，让实验证据与写作语言无关，也让英文论文和中文学位论文能消费同一份证据。

<a id="skills"></a>

## 4. 所有 skill 的职责

### 顶层入口（`router/`，1 个）

| skill | 作用 |
|---|---|
| `research-router` | 判断请求属于 E、P、T 还是 F，检查两个交接文件（论文合同、论断账本）是否就绪 |

### E 实验证据链（`research/`，17 个）

与写作语言无关：文献、复现、实验计划、运行、结果审计、论断判定。入口 `experiment-pipeline`。

| skill | 作用 |
|---|---|
| `experiment-pipeline` | 实验链入口，按需路由或连续推进课题，支持四处可选决策、预算与断点恢复 |
| `literature-search` | 多源文献检索、可审计文献池与 DOI 核验；按需用 DeepXiv 补检索和章节取证 |
| `literature-review-zh` | 中文综述、英文深度调研、查新、证据比较表与 DeepXiv 缓存导入 |
| `paper-deep-reader` | 单篇逐图表精读、速览、页码可追溯的证据卡 |
| `research-idea` | [选题、返修、续跑与快评](./docs/USER_GUIDE.md#idea)。从引文和正文定位最近前作，逐条查新，设计最小辨别实验 |
| `citation-checker` | LaTeX / PDF 引文、BibTeX 审计和题录逐字段核对 |
| `experiment-plan` | 实验卡、基线、指标、种子与停止条件；可查目标会议的证据缺口 |
| `experiment-run` | 执行已批实验卡，含可复现环境、训练模式和运行清单 |
| `experiment-queue` | 在 GPU 服务器上批量实验的调度、OOM 重试与进度监控 |
| `paper-reproduction` | README 优先的论文仓库复现，产出可审计证据包；含**只读仓库分析**模式 |
| `research-explore` | 经作者明确授权的候选性探索（改进变体、短跑），不冒充复现 |
| `safe-debug` | 诊断报错、OOM、NaN 和异常结果，保留阶段级排查 |
| `result-audit` | 审实验结果的来源、归一化、公平性与混杂；含**声称前闸门**（先重跑再下结论） |
| `result-to-claim` | 逐条论断判定实验能支撑到什么程度，写出论断账本 |
| `literature-download` | 通过开放获取、出版社或已授权的机构入口取得全文与补充资料 |
| `bilingual-paper-reader` | 生成中英双语对照 Markdown，保留图表、公式和来源映射 |
| `paper-pdf-translation` | 逐页翻译论文 PDF，生成尽量保留原版式的简体中文图片型 PDF |

### P 英文论文链（`paper/`，14 个）

想法、论文合同、写作、回查、审稿、投稿、rebuttal。入口 `paper-pipeline`。其中 Supervisor-Skills 的一批 skill 是判断层。

| skill | 作用 |
|---|---|
| `paper-pipeline` | 英文论文链入口，按阶段路由并执行阶段间交接门 |
| `tech-paper-template` | 论文逻辑骨架的思考模板；含 **benchmark 论文模式** |
| `paper-writer` | 从作者的材料起草各章；含**引言模式**与**各章节写作手册** |
| `paper-polish` | 润色、校准语气、去 AI 腔、中译英；含**修订闸**（内容锁脚本与读者优先修订） |
| `review-simulator` | 稿件快审、模拟同行评审、期刊模式和复审 |
| `rebuttal-writer` | 审稿回复：**策略层**（按评审人心态定策略）加执行层（rebuttal 与逐条答复信） |
| `integrity-audit` | 论断是否被引用与作者自己的证据支持；过度声称、文本复用、可复现声明 |
| `stats-audit` | 统计报告审计：n、误差线、检验、多重比较、种子数、基准显著性 |
| `venue-compliance` | 对照某一会议 / 期刊的投稿规则、匿名泄露与清单 |
| `submission-package` | 稿件附带声明、投稿信、数据与代码共享审计 |
| `latex-toolkit` | LaTeX 编译诊断、安全编辑、arXiv 与 camera-ready 打包 |
| `survey-paper-writer` | 综述 / 述评论文的规划、分类法与写作 |
| `sr-screener` | 系统综述 / 范围综述的筛选（PRISMA 计数、双盲复核与仲裁） |
| `paper-to-patent` | 从科研材料起草中文技术交底书和发明专利文档 |

### T 中文学位论文链（`thesis/`，8 个）

选题、章节、写作与润色、格式、评审、评阅意见回复、答辩。入口 `thesis-pipeline`。

| skill | 作用 |
|---|---|
| `thesis-pipeline` | 学位论文链入口，按阶段路由 |
| `thesis-literature` | 本地 `.bib` / Zotero 检索、去重合并、读文献写综述章、`\cite{}` 与 GB/T 7714 BibTeX |
| `thesis-polish-zh` | 段落润色、公式与图片描述、整章结构重构 |
| `latex-thesis-zh` | 中文 LaTeX 学位论文：编译诊断、GB/T 7714、学校规范终检、评阅意见回复 |
| `paper-format-agent` | Word（`.docx`）论文的格式检查与修复，带内容指纹证明正文未被改动 |
| `thesis-reviewer` | 盲审式宏观评审与语义精审（重复、术语冲突、跨章衔接） |
| `research-proposal` | 开题报告、科研项目申请和研究计划撰写与审查 |
| `manuscript-to-word` | Markdown 转 Word，生成原生公式、三线表、题注与文献样式 |

### F 图与汇报层（`presentation/`，9 个）

数据图、示意图、幻灯片、海报，被 P、T 按需调用。入口 `presentation-pipeline`。

| skill | 作用 |
|---|---|
| `presentation-pipeline` | 图表与汇报的入口，包括动机图、总览图与结果图设计 |
| `data-plotting` | 科研数据图、Python / R 期刊图、多面板布局和导出检查 |
| `drawio-figures` | 可编辑的 draw.io 技术路线图 / 框架图；含**图片重建**与 **SVG 流程图**模式 |
| `tikz-figures` | TikZ / LaTeX 配图，带模板库与静态检查 |
| `ai-figure-pipeline` | AI 生成示意图：分析仓库、出图计划、渲染并视觉审计，再拆成可编辑 PPT |
| `beamer-talk` | 学术 Beamer 幻灯片；含**学位论文仓库模式**（原答辩 Beamer，只读抽取论文并做忠实度检查） |
| `defense-pptx` | 套学校 PPTX 模板的可编辑答辩稿 |
| `academic-poster` | 学术海报：一句话论点、版面与文字预算、可编辑 PPTX |
| `paper-to-pptx` | 单篇论文组会或多篇方向综述，保留图件、出处和讲稿备注 |

<a id="flow"></a>

## 5. 各条链如何协作

```text
                  E 实验证据链 = research/
   文献 → 复现 → 实验计划 → 运行 → 结果审计 → 论断账本 (claim_id)
              ▲ 论文合同 C1..Cn                │ 只有 yes / partial 的论断下发
              │                                ▼
   P 英文论文链 = paper/                    T 中文学位论文链 = thesis/
   想法→合同→写作→回查→审稿→投稿→回复       选题→章节→写作→格式→评审→评阅意见回复→答辩

   F 图与汇报层 = presentation/：被 P、T 按需调用
   顶层入口 = router/：research-router
```

- P 与 T **互不路由**，都消费 E 产出的论断账本。
- 论文合同与论断账本的格式、校验脚本 `ledger_map.py` 与单测在 [contracts/](./contracts/)。
- 稿件句子的抽取是词法的，漏抽的句子 `check-links` 看不到；`thesis-reviewer` 的论断对账是阅读判断，没有脚本兜底。详见[已知限制](#limits)。

常用命令（仓库根目录）：

```text
python contracts/ledger_map.py claims PAPER_CONTRACT.md                      合同的论断表 -> experiment-plan 的 claims
python contracts/ledger_map.py gate PAPER_CONTRACT.md claim-ledger.csv       写作前：每条论断能写到什么程度
python contracts/ledger_map.py check-links MS.csv LINKS.csv claim-ledger.csv 稿件句子不得强于论断判定
```

<a id="layout"></a>

## 6. 目录结构与命名约定

```text
researchbox/
  README.md                 项目介绍（本文）
  LICENSES.md               来源与许可证登记
  .editorconfig  .gitattributes  .gitignore
  router/                   顶层入口包：research-router
  research/                 E 实验证据链：17 个 skill
  paper/                    P 英文论文链：14 个 skill
  thesis/                   T 中文学位论文链：8 个 skill
  presentation/             F 图与汇报层：9 个 skill
  contracts/                链间契约：保真规则、论文合同、论断账本、词表，及 ledger_map.py 与单测
  docs/                     文档：演练、上游同步策略、仅自用边界、精简记录、科研手册
    walkthrough/            用真实脚本跑通的端到端演练（合成数据）
    handbook/               上游科研手册：zh 中文、en 英文镜像、assets 插图
  scripts/                  仓库级脚本：lint_all.py、upstream_diff.py
```

每个包的内部结构相同：

```text
<pack>/
  README.md  AUTHORING.md  INDEX.md        说明、规范、索引（INDEX.md 由脚本生成，勿手改）
  external_skills.txt                      可按名称路由到的其他包的 skill 名单
  scripts/                                 lint_skills.py、lint_project.py、check_shared_sync.py、build_meta.py
  skills/<skill-name>/
    SKILL.md                               英文或中文主体，frontmatter 含 name、description、metadata.stage
    PROVENANCE.md                          来源与相对上游的改动
    agents/openai.yaml                     Codex 元数据
    references/  scripts/  assets/  tests/ 按需深度材料、确定性脚本、模板、自带测试
```

命名约定：

- **目录**：小写英文，不带序号和拼音。五个包名就是它负责的链或层：`research`、`paper`、`thesis`、`presentation`，加顶层的 `router`。
- **skill 名**：小写 kebab-case，等于目录名，全仓唯一（`lint_all.py` 会检查）。四条链和层的入口统一叫 `*-pipeline`；一部分中文专用的 skill 名带 `-zh`。
- **折叠进来的模式**：单文件模式放在 `references/<模式名>.md`，带脚本和模板的模式放在 `references/<模式名>/workflow.md`，目标 `SKILL.md` 里写入口，不单独成 skill。
- **文档**：根目录和 `docs/` 下的说明文档用中文；`SKILL.md` 多数为英文，T 链和部分 E 链 skill 为中文（各包 `AUTHORING.md` 写明）。

<a id="maintain"></a>

## 7. 维护与检查

```text
python scripts/lint_all.py                    所有包的 lint、共享文件同步、契约单测
python scripts/lint_all.py --strict-sections  另把缺标准章节当作错误
python scripts/upstream_diff.py               与上游 Supervisor-Skills 的差异（上游副本在仓库外，用 --upstream 或 $SUPERVISOR_SKILLS_DIR 指定）
python -m pip install -r scripts/requirements-test.txt  安装测试依赖
python scripts/test_all.py                   分进程运行仓库中的各技能测试（下载器 JS 测试需 Bun）
python docs/walkthrough/run_walkthrough.py    重新生成演练
```

改某个包里的 skill 之后，在该包目录下重新生成索引再检查：

```text
cd paper
python scripts/build_meta.py && python scripts/lint_skills.py && python scripts/lint_project.py && python scripts/check_shared_sync.py
```

每个包的 `AUTHORING.md` 是该包的规范，lint 会强制其中机械可检查的部分（`SKILL.md` 正文不超过 500 行、description 字数与格式、sibling skill 引用必须指向真实存在的 skill、不得有机器特定的绝对路径等）。

自带测试的 skill 在各自目录下运行，例如：

```text
cd thesis/skills/latex-thesis-zh && python -m pytest tests -q
```

<a id="history"></a>

## 8. 精简与重排的历史

- **2026-11-20**：建仓，把几套来源不同的 skill 合集按三链一层重构（阶段 0 到 7）。
- **2026-11-23 精简**：67 个 skill 并入或删除为 49 个，合并的做法是把旧 `SKILL.md` 折成目标 skill 的 `references/<旧名>.md`，不丢内容。对照表见 [docs/SLIMMING.md](./docs/SLIMMING.md)。
- **个人科研流程精简**：扩展后从 66 个入口收敛为 49 个，移出 6 个应用，11 项能力并入现有技能。DeepXiv 作为检索与综述的按需模式接入。
- **2026-11-23 重排**：目录从 `heji/<序号>_中文名/unified-*-skills/` 改成根目录下的 `router/`、`research/`、`paper/`、`thesis/`、`presentation/`；把 `contracts/`、`docs/` 提到根目录；上游 Supervisor-Skills 副本等不属于项目的文件移出仓库。对照表见 [docs/README.md](./docs/README.md)。

要回到旧结构，用 `git log` 找到对应提交后 `git revert`；旧文件夹名也还在 git 历史里。

<a id="limits"></a>

## 9. 已知限制

- **绝大多数 skill 与脚本没有被实际运行过。** 成熟度判断基于文档、目录结构和测试是否存在。已实际运行的只有：各包的 lint；`ledger_map.py` 的 22 个单测；自带测试 `result-to-claim`（10）、`experiment-plan`（21）、`integrity-audit`（19）、`citation-checker`（62）、`latex-thesis-zh`（1118，另跳过 7）、`thesis-literature`（52）、`experiment-run`（13）、`beamer-talk`（253，另跳过 6）；以及 `docs/walkthrough/` 的演练。其余 skill 的测试没有跑。真实的远程执行、GPU、各 skill 由模型执行时的表现都没有验证。
- **没有覆盖 RAG、Agent Memory 方向的实验评测协议**（检索器对比、记忆机制消融、基线选择），需要作者自己设计，可用 `experiment-plan` 起草。
- **稿件论断账本由词法抽取**，漏抽的句子 `check-links` 看不到，需要手工补行；见 [contracts/CLAIM_LEDGER.md](./contracts/CLAIM_LEDGER.md)。
- **`thesis-reviewer` 的论断对账是阅读判断，没有脚本**；T 链只有 `experiment-pipeline` 到账本这一段是可机检的。
- 需要机构权限、第三方 API、图像生成或排程的工作流依赖宿主和本地配置。各技能说明有依赖与降级路径。
- **行尾未统一**：仓内约 1000 个文件是 CRLF（来自各上游），`.gitattributes` 保持 `* -text`，不做转换。
- 本机没装可选依赖时，`defense-pptx`（`python-pptx`）、`paper-format-agent`（`python-docx`）、`literature-search`（`requests`、`pyalex`、`arxiv`）的自带测试会在收集阶段报 `ModuleNotFoundError`，装上依赖后再跑；这与目录结构无关，精简和重排前后结果相同。
- 各技能的许可来自各自的上游，使用与再分发范围见来源登记。

<a id="docs"></a>

## 10. 文档导航与许可

| 文档 | 内容 |
|---|---|
| [docs/README.md](./docs/README.md) | 文档索引与目录改名对照表 |
| [docs/walkthrough/WALKTHROUGH.md](./docs/walkthrough/WALKTHROUGH.md) | 合同 → 实验计划 → 论断账本 → 写作门控 → 稿件核对的端到端演练 |
| [docs/SLIMMING.md](./docs/SLIMMING.md) | 两轮技能精简记录、旧入口到模式的对照 |
| [docs/UPSTREAM.md](./docs/UPSTREAM.md) | Supervisor-Skills 的同步策略与本地改动清单 |
| [docs/SELFUSE.md](./docs/SELFUSE.md) | 仅自用的边界，以及一旦分享要先处理什么 |
| [contracts/](./contracts/) | 保真规则、论文合同、论断账本、词表、`ledger_map.py` |
| [docs/handbook/zh/](./docs/handbook/zh/) | 上游科研手册（中文，含博士生科研入门 PDF），`en/` 为英文镜像 |
| 各包 `README.md`、`AUTHORING.md`、`INDEX.md` | 该包的说明、编写规范、skill 索引 |

本 README 负责解释怎么理解和使用这套系统；具体执行契约以各 skill 的 `SKILL.md`、`contracts/` 与脚本行为为准。遇到不一致，核对并修正文档，不要凭历史示例绕过检查。

**许可**：技能集合按个人科研用途维护。各来源的许可证与限制见 [LICENSES.md](./LICENSES.md)。
