# ResearchBox 使用手册

ResearchBox 是给 Codex 和 Claude Code 用的科研技能集合。每个 skill 把一项任务的输入、步骤、交付物和核验规则写进 `SKILL.md`，并在需要时调用同目录的脚本、参考文档和模板。适合从实验记录、论文或草稿开始工作的学生和研究者。

## 推进完整课题 {#continuous}

在课题目录里说“用 experiment-pipeline 帮我把这个课题从调查做到结果分析，只用已提供的数据，本地 CPU 最多两小时”。如果只要单项交付物，直接指定即可。

| 你希望参与的决定 | 启动时怎么说 |
|---|---|
| 选题 G1 和正式实验 G3 | 直接要求推进完整课题，默认只在这两处停 |
| 四处全开 | 四个关键节点都问我，写代码前核对资源，分析后让我决定写、补还是改 |
| 自定义 | 全自动，但正式实验前问我 |
| 不等待人工决定 | 全自动做完，限本地 CPU 两小时，不联网、不付费 |

G1 可以只选方向，也可一并批准列明的试跑上限。没有运行额度时不会自行试跑。工程冒烟和先导判断分别通过才进入 G3。G4 的补跑清单和成本已明确批准且旧检查仍有效时，直接按原范围执行。修改数据、命令、版本或成本后重新核对。

全自动先遵守指定终点。证据充分时优先写本地英文技术初稿，学位论文交论证和修订材料。有明确且能改变判断的缺口时才在预算内补实验，默认不改方法。其他情况交分析报告。用户可以说“暂停后续提交”“取消这个课题已启动的受管作业”或“继续本课题”。继续不会替代未回答的决定。

在 `PIPELINE.md` 查看决定，运行清单核对退出状态、代码快照和原始指标，`claim-ledger.csv` 查看结论范围。进展报告位于 `outputs/experiment-pipeline/handoff.md`。宿主负责继续推进，已派发的独立队列可在会话断开后运行。首版支持本地 Python 实验及授权 Linux 主机上的严格队列，后者仍需真实 GPU 实测。参见[完整演练](walkthrough/CONTINUOUS_RESEARCH.md)。

## 从选题到实验设计 {#idea}

在课题目录里告诉 Agent 你手上有什么、想解决的具体问题和资源上限。以下四种请求可独立使用。

| 使用场景 | 可以直接说 |
|---|---|
| 生成 | 用 research-idea 从这两篇 PDF 和失败日志找值得做的方向。只有一张显卡，先给能否决错误想法的最小实验。 |
| 返修 | 用 research-idea 查新这份草稿。先核对机制最接近的前作，若已覆盖，优先看我的第二个方向，保留初稿。 |
| 续跑 | 接着上次选题做，算力从两张卡减到一张，只重做受影响的判断。 |
| 快评 | 用 research-idea 快评这条假设，只列主要风险和下一步。 |

完整调查保留一份 Markdown 报告。优先看最近工作已经证明了什么、剩下的差异是否值得验证，以及哪种结果会让你停止投入。出现证据不足时按报告列出的缺口补材料。换会话后从课题的 `PIPELINE.md` 恢复，保留它指向的工作目录，避免丢失证据和剩余预算。

作者选定通过完整检查的方向后，英文论文由 `tech-paper-template`、学位论文由 `thesis-pipeline` 填论文合同。再让 `experiment-plan` 从 Claims 表生成待审批的 P0 实验卡。快评、自审和先导观察都不会自动授权跑实验。更多细节见[工作记录与续跑](../research/skills/research-idea/references/investigation.md)。

## 安装与确认 {#install}

准备包含 `scripts/install.py` 的 ResearchBox 工作副本和 Python 3.9 或以上版本。在仓库根目录预览要安装的技能，然后执行与宿主对应的一行。

```bash
python scripts/install.py --list
python scripts/install.py --agent codex
python scripts/install.py --agent claude
```

Codex 目标目录是 `~/.agents/skills`，Claude Code 目标目录是 `~/.claude/skills`。当前会话未发现新技能时，新开会话。安装器会保留已有同名目录。已有同名技能时，先核对来源，再使用 `--skills-dir` 指定独立目录检查新版，或按宿主的管理方式更新。

推荐 `python scripts/install.py --agent codex --pack router --pack research --pack paper`。仅实验共 18 项，英文组合 32 项，学位论文组合将 `paper` 换成 `thesis` 共 26 项。涉及图表或汇报时加上 `presentation`。实验包内置 `experiment-pipeline/scripts/contracts/ledger_map.py`，安装后可以脱离原仓库运行。

## 第一次使用 {#first-run}

安装后，在 Agent 对话里提供手上的材料，并说明想拿到什么。任务还不明确时，交给 `research-router`。

```text
用 research-router。我有一份实验方案、三个随机种子的结果和英文论文草稿。
先判断我应该从哪个阶段开始，并检查缺少哪些交接物。
```

已经知道交付物时，可以直接点名技能。

| 手上的材料 | 在对话中指定 | 可以拿到 |
| --- | --- | --- |
| 一篇论文 PDF | `paper-deep-reader` | 有图表、推导例子和证据强度判断的精读 |
| 一篇需要全文对照阅读的论文 | `bilingual-paper-reader` | 中英 Markdown、原图原表和来源映射 |
| 一个面向学位论文的选题 | `research-proposal` | 带问题、证据、方法和可行性检查的开题稿 |
| 结果、统计表和原始输出 | `result-audit`，再用 `result-to-claim` | 审计记录和逐条论断账本 |
| Markdown 学位论文和学校格式 | `manuscript-to-word` | 带可编辑公式、表格、题注和引文的 Word 稿 |
| 论文 PDF 和组会时长 | `paper-to-pptx` | 有原文图件、出处和讲稿备注的中文幻灯片 |
| 多篇论文或一份本地 DeepXiv 证据缓存 | `literature-review-zh`，再用 `paper-to-pptx` | 按方法、数据集、指标和可比条件组织的方向综述 PPT |

## 做一场方向综述汇报 {#survey}

1. 用 `literature-search` 找候选论文。手上已有论文或题录时，可以从现有材料开始。已配置 DeepXiv 时，可点名用它补 arXiv 检索并定位实验章节。
2. 用 `literature-review-zh` 按研究问题和方法分组，整理证据比较表。记录数据集与划分、基线、指标、评估条件和原文位置。已有 DeepXiv 检索 JSON 或证据缓存时，先导入候选，再核对原文。
3. 把证据比较表交给 `paper-to-pptx`，同时提供听众和时长。让它生成带原图出处和讲稿备注的可编辑 PPTX。比较分数时，把数据划分、指标和评估设置一起写在页上。

```text
用 literature-review-zh 读这几篇论文，比较方法、数据集、基线和评估条件，给每条结果标出原文位置。
再用 paper-to-pptx 做一份 15 分钟的中文组会 PPT，保留关键图和讲稿备注。
```

## 实验证据如何交给写作 {#evidence}

1. **把想证明的事写下来。** 用 `PAPER_CONTRACT.md` 的 Claims 表给每条论断一个稳定编号，从 C1 开始。记录最低证据、基线以及该排除的解释。
2. **按论断做实验。** 用 `experiment-plan` 写实验卡，用 `experiment-run` 执行已批准的任务。保留命令、配置、种子、运行状态和原始输出。
3. **逐项审阅结果。** 用 `result-audit` 检查来源、公平性和混杂，再由 `result-to-claim` 写判定和证据指针。
4. **按判定写结果。** `yes` 可写入账本支持的结论。 `partial` 需要可用的 `revision` 窄化表述。 `no`、缺少证据或完整性失败的论断留在待验证列表。
5. **用稿件账本回查。** 用 `integrity-audit` 抽取稿件候选论断，读稿补齐遗漏句子，再把稿件句子编号关联到研究论断编号。

仓库根目录有一套用合成夹具跑真实校验程序的演练。

```bash
python docs/walkthrough/run_walkthrough.py
```

演练先让过度表述的草稿触发错误，再收窄措辞并复查。两个写作包均可读取实验包交出的账本。账本校验能发现记账和判定不一致，证据强度和科学判断仍需阅读原始结果。

## 跨会话续接与组会

在已有课题目录里说「用 experiment-pipeline 接着做，先核对上次失败和最新账本」或「生成带证据链接的组会交接」。交接可交给 `paper-to-pptx` 做项目进展汇报。需要复核现成图表时，让 `presentation-pipeline` 从没读过稿件的读者视角检查渲染结果。文献里有未验证条件时，用 `research-idea` 先拟一张低成本探针卡。

更正论断时保留旧判定的来源，在 `PIPELINE.md` 追加更正。用 `python contracts/ledger_map.py impact C2 MS.csv LINKS.csv --visual-links VISUALS.csv` 定位稿件与组会页，再运行原有账本校验。

## 可选的无人值守探索

在 `research-explore` 中显式调用无人值守模式。先在执行主机用 `plan` 预览，再由作者批准指纹并启动 `run`，运行中可用 `status`、`stop`、`resume`。详见 [输入示例与命令](../research/skills/research-explore/references/unattended-probes.md)。

## 计算机科研评测、证据比较和选投

- **规划与核验评测。** 用 `experiment-plan` 的通用评测模式固定对照、评测单位和判定。执行后用 `result-audit` 从逐项结果重算配对正确率或中位数及比值。准备进入写作时，用比较报告的具体指标键验证论断账本。 [评测协议](../research/skills/experiment-plan/references/evaluation-protocol.md) · [比较输入示例](../research/skills/result-audit/references/paired-comparison.md) · [离线演练](walkthrough/COMPARISON.md)
- **比较论文。** 用 `literature-review-zh` 记录数据版本、基线、指标口径、资源条件和原文位置。同一工作用稳定 ID 保存各版本差异。 [证据比较表](../research/skills/literature-review-zh/references/cs-comparison.md)
- **找投稿目标。** 目标未定时，用 `paper-pipeline` 根据稿件主张、近期同主题论文和官方收稿范围列候选。选定会议届次及 track 或期刊后，用 `venue-compliance` 核对官方规则。 [投稿候选](../paper/skills/paper-pipeline/references/venue-discovery.md)
- **诊断章节逻辑。** 对 `paper-polish` 说「先做反向提纲，再指出论断、段落和证据哪里断开」。 [反向提纲](../paper/skills/paper-polish/references/scope-and-tradeoffs.md#reverse-outline-for-section-level-logic)

## 依赖与排查 {#troubleshooting}

- **技能没有出现。** 确认当前宿主，运行 `install.py --list` 查看选中的包，再检查目标目录中是否有技能的 `SKILL.md`。新开会话使宿主重新发现技能。
- **找不到脚本。** 从安装后的技能目录读取 `scripts/`。契约校验和演练位于仓库副本中。
- **缺少 Python 包。** 在虚拟环境里按该技能的依赖文件安装。复现编排使用 Python 3.11 或更高版本。
- **需要 Word、PDF 或绘图。** 按工作流准备所需的转换工具，例如 Word 渲染需要可用的文档渲染器，R 绘图需要 R，版式翻译需要可用的图像生成能力。
- **下载或联网查文献报错。** 检查机构或 API 权限，优先尝试开放获取来源。拿不到授权全文时可交给 Agent 处理你已有的文件。
- **DeepXiv 导入后还需核验。** 导入记录保留为候选。正式引用前检查论文版本和原文，尤其是指标、数据集与设置的对应关系。

## 项目维护 {#maintenance}

```bash
python -m pip install -r scripts/requirements-test.txt
python scripts/lint_all.py --strict-sections
python scripts/test_all.py
```

测试按技能目录隔离运行。文献下载器的 JavaScript 测试需要 Bun。部分测试依赖 LibreOffice、TeX 或 Typst 等系统工具。具体依赖与功能边界记录在技能内。使用上游脚本或素材前，按对应来源许可确认使用范围。
