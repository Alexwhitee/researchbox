# ResearchBox 使用手册

ResearchBox 是给 Codex 和 Claude Code 用的科研技能集合。每个 skill 把一项任务的输入、步骤、交付物和核验规则写进 `SKILL.md`，并在需要时调用同目录的脚本、参考文档和模板。适合从实验记录、论文或草稿开始工作的学生和研究者。

## 安装与确认 {#install}

准备包含 `scripts/install.py` 的 ResearchBox 工作副本和 Python 3.9 或以上版本。在仓库根目录预览要安装的技能，然后执行与宿主对应的一行。

```bash
python scripts/install.py --list
python scripts/install.py --agent codex
python scripts/install.py --agent claude
```

Codex 目标目录是 `~/.agents/skills`，Claude Code 目标目录是 `~/.claude/skills`。当前会话未发现新技能时，新开会话。安装器会保留已有同名目录。已有同名技能时，先核对来源，再使用 `--skills-dir` 指定独立目录检查新版，或按宿主的管理方式更新。

只做英文论文时可安装 `router`、`research`、`paper`，学位论文则安装 `router`、`research`、`thesis`。涉及图表或汇报时加上 `presentation`。重复指定 `--pack` 可以选择多个包。保留仓库副本用于运行 `contracts/ledger_map.py`。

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
