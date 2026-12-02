---
name: thesis-polish-zh
description: >-
  中文学位论文段落级润色与人味化：学术润色、术语统一、公式规范、逻辑优化，以及降低模板化/AI 腔、改写得更自然，
  输出到草稿目录并附修改说明。Use when the user asks 润色这段、改写成学术段落、术语统一、降 AI 味、人味化、
  去模板化, 公式规范化, 符号一致性, 图片描述 for Chinese thesis prose (also works on English passages).
  Covers 整章重构 and 多节论证重排 through a chapter structure mode. Meaning-changing edits are flagged.
  For English/LaTeX number and citation lock checks use paper-polish.
metadata:
  stage: write
---

# 学位论文润色与人味化（thesis-polish-zh）

## 概述

中文学位论文**段落级**润色与人味化：学术润色、术语统一、公式规范、逻辑优化，以及降低模板化和 AI 腔。输入是 Markdown 或粘贴的草稿段落，输出写到草稿目录并附修改说明，不直接改正文源文件。

## 何时使用

- 要润色一段、改写成学术段落、统一术语、降 AI 味、人味化、去模板化。
- 对象是中文学位论文正文（英文段落也可处理）。
- 输入是 Markdown 或粘贴的文本。若对象是中文 `.tex` 工程、需要行号定位和润色前后的漂移核对，用 `latex-thesis-zh`。

## 目录约定

- 润色/改写结果默认保存到草稿目录 `my-thesis/`，命名 `第X章_主题_年月日.md`；正文目录（默认 `论文章节/`）里的源文件不直接改，由作者核对后合并。
- 目录名与你的项目不同时，在对话里说明即可。

## 学术诚信与正当使用

- 论文属于作者本人：本技能辅助结构、审查、润色与解释，不替代原创研究与学术判断，不代写可提交的全文，不决断创新点或实验方案。
- 不建议把输出不经实质性修改直接提交；改动若可能影响原意、数据或引用，必须逐条标出请作者确认，不得静默修改。
- 不以规避查重或 AI 检测为目的：本技能中的检测/统计类脚本与「AI 痕迹」条目只用于指出需要作者自己重写的段落，不是要优化的分数。
- 学校与学院的格式、查重、AIGC 规定优先于本技能的任何建议。
- 人味化的目的：提升基于本人研究与想法、经 AI 辅助起草后文本的自然度与学术感。真实学术表达，而非规避检测。
- `scripts/ai_detector.py`、`scripts/text_analyzer.py` 是自检辅助：它们指出句长均匀、机械过渡、套话密集的段落，供作者自己重写；不要以压低它们的输出为目标，也不要据此声称通过任何检测。

## 与相邻技能的分工

| 需求 | 用哪个 |
|---|---|
| 整章逻辑与结构重做 | 下方的整章结构模式 |
| 评审意见、语义精审、AI 痕迹审查报告 | `thesis-reviewer` |
| 中文 `.tex` 工程的编译、GB/T 7714、章节写作规范、评阅意见回复 | `latex-thesis-zh` |
| 英文或含 LaTeX 的文本：润色前后数字、引用、公式、断言强度的机检 | `paper-polish`（论文项目） |
| 英文稿语言润色与翻译 | `paper-polish`（论文项目） |
| 中文 `.tex` 工程内逐段润色、AI 痕迹诊断与消除，需要行号定位或润色前后的漂移核对 | `latex-thesis-zh`（`polish`、`expression`、`deai` 模块） |

划分依据是输入形态：Markdown 或粘贴文本用本技能；`.tex` 工程用 `latex-thesis-zh`。中文去 AI 味的规则以 `latex-thesis-zh` 的 `deai` 模块为准；本技能的 `humanizer-zh-patterns.md` 是写作时的快速自检清单，二者有出入时以前者为准。冒号、分号本身不是 AI 痕迹，只有整段靠分号串联、或补造材料里没有的因果才需要改。

## 模式选择

| 模式 | 适用场景 | 输出 |
|------|----------|------|
| **格式化/润色** | 「润色这段」「改写成学术段落」「术语统一」「公式规范」 | 规范学术段落，保存为 `my-thesis/第X章_主题_年月日.md` |
| **人味化** | 「降 AI 味」「人味化」「去 AI 痕迹」「改写得更自然」 | 工学/运筹风格改写，可选运行 ai_detector/text_analyzer，保存到 my-thesis |
| **公式规范化** | 「公式规范化」「符号一致性检查」「全文符号统一」「公式风格转换」「算法对比描述」 | 读 `references/formula-normalizer.md`：规范 Markdown/LaTeX 公式写法，查全文符号一致，起草经典算法对比模板（LaTeX 公式编号、断行、编译层面的问题用 `latex-thesis-zh`） |
| **整章结构** | 「整章重构」「多节结构重排」「方法章论证重写」 | [章节结构模式](references/chapter-structure-refactor/workflow.md)，明确章节职责和论证主线后再改写 |
| **图片描述** | 「图片描述」「插图叙述」「图表正文说明」「如何在正文中描述图」 | 读 `references/image-description.md`：把图写成与论点挂钩的正文叙述，图是证据、文字承载论证（画图本身用 `presentation-pipeline`（图件设计模式） 或 `drawio-figures`） |

根据用户表述选择模式（后两种模式的完整流程在各自的参考文件里）；未明确时，若用户给的是草稿段落且要求“润色/规范”，走格式化/润色；若强调“人味/自然/去 AI”，走人味化。

---

## 一、格式化/润色模式

### 核心要点

- 将反复出现的限定改成具体范围。例如「以下结果来自两份短查询数据集」保留了读者需要的适用条件。有不利指标时同时说清收益和代价，例如「在同一测试集上，中位延迟由 100 ms 降至 60 ms，准确率由 90% 降至 89%」（示例数字）。保留影响解释的反例、不确定性与学校要求的披露。
- 用户提供同类段落时，可标注每句承担的职责，再用作者原有证据重写。逐句核对数字、引用、条件和论断强度，保持既有文风和模板要求。

- **段落级润色**：输出可直接插入论文的连续文本段落，不含 Markdown 标题（#、##）。
- **每次输出 MD 文件**：命名 `第X章_主题_年月日.md`，保存到工作目录 `my-thesis/`。
- **学术风格**：符合学位论文规范，术语见 [references/terminology.md](references/terminology.md)，公式见 [references/formula-templates.md](references/formula-templates.md)。
- **人类写作倾向**：适当长短句、多样过渡（鉴于此、反观之）、学术限定（在多数情况下、现有证据表明），避免“首先、其次、最后”式模板与典型 AI 句式。
- **默认 humanizer-zh 自检**：输出前对段落做一次去 AI 痕迹自检，对照 [references/humanizer-zh-patterns.md](references/humanizer-zh-patterns.md)（删除填充短语、打破公式结构、变化节奏、信任读者、删除金句；用快速检查清单扫一遍）。

### 工作流程

1. 接收草稿段落或技术要点  
2. 语义分析，识别章节归属与润色需求  
3. 术语规范化（查阅 terminology.md）、公式规范化（查阅 formula-templates.md）、逻辑优化  
4. **humanizer-zh 自检**：按 [references/humanizer-zh-patterns.md](references/humanizer-zh-patterns.md) 快速检查清单过一遍，修正 AI 痕迹  
5. 输出纯段落 Markdown 并保存到 `my-thesis/`

详细步骤与示例见 [references/workflow.md](references/workflow.md)。

### 论文章节适配（示例，按你自己的论文调整）

- 第3章：通行性分析（车辆动力性、土壤力学、通行性量化）  
- 第4章：路径规划（A*、启发函数、代价函数）  
- 第5章：运输调度（VRP/PDP、数学模型、优化方法）  
- 第6章：实验验证（实验设计、结果分析、性能对比）

---

## 二、人味化模式（工学/运筹中英文）

### 工作流

1. **分析文本**：可选运行 `scripts/ai_detector.py`（`--lang zh` 或 `en`），检测句长均匀度、机械过渡词、抽象套话、词汇多样性等。  
2. **应用改写策略**：**先**按 [references/humanizer-zh-patterns.md](references/humanizer-zh-patterns.md) 的模式与 5 条核心规则做一遍去痕迹与自然化，**再**叠加本技能的工学/运筹术语与 [references/rewriting-principles.md](references/rewriting-principles.md)（句子节奏、减少抽象脚手架、消除机械过渡、学术语气与限定、落到具体性）；术语与 [references/terminology.md](references/terminology.md)、[references/engineering-patterns.md](references/engineering-patterns.md) 对齐。  
3. **改写并说明**：中文可附【修改说明】3–5 条；默认保存到 `my-thesis/`，命名同格式化模式。

### 学科规范摘要

- 通行性：VCI/CI、沉陷、坡度、地质灾害风险等，表述可量化。  
- 路径规划：A*、启发函数、代价函数、栅格地图等。  
- 车辆调度：CVRP、PDP、容量约束、时间窗等。  
- 实验与仿真：基准算法、对比实验、MAE/RMSE、计算时间等。

详见 [references/engineering-patterns.md](references/engineering-patterns.md)、[references/rewriting-examples.md](references/rewriting-examples.md)。

### 脚本与工具

- **ai_detector.py**：AI 写作模式检测（自检辅助，指出要重写的段落，不是要优化的分数），`python scripts/ai_detector.py input.txt --lang zh`（或 `en`），支持 `--detailed`、`--json`。  
- **text_analyzer.py**：句长分布、TTR、过渡词密度等，`python scripts/text_analyzer.py input.txt`，或 `original.txt revised.txt --compare`。  
- 中文可选依赖：`jieba`（见 `requirements.txt`）。

### 自检清单（人味化后）

- [ ] 句长有变化（短/中/长结合）  
- [ ] 机械过渡词已减少或替换  
- [ ] 抽象套话已替换为具体概念或术语  
- [ ] 至少一处具体方法/参数/场景或学术限定  
- [ ] 原意与引用、数据完整保留  
- [ ] 学科用语符合工学/运筹习惯  
- [ ] **humanizer-zh**：无连续三句同长、破折号不过多、无三段式堆砌、连接词（此外/然而等）未堆砌；已按 [references/humanizer-zh-patterns.md](references/humanizer-zh-patterns.md) 快速检查清单自检

---

## 输出约定（两模式通用）

- 润色/改写结果**必须**输出到 `my-thesis/`，命名格式 `第X章_主题_年月日.md`。  
- 不改变原意与关键数据、引用；不捏造文献或数据。

---

## 参考文档

- [references/terminology.md](references/terminology.md)：术语标准化  
- [references/formula-templates.md](references/formula-templates.md)：公式模板  
- [references/workflow.md](references/workflow.md)：格式化润色流程与示例  
- [references/rewriting-principles.md](references/rewriting-principles.md)：人味化改写原则（工学/运筹）
- [references/engineering-patterns.md](references/engineering-patterns.md)：工学/运筹用语与写作惯例
- [references/rewriting-examples.md](references/rewriting-examples.md)：人味化 before/after 示例
- [references/formatting-examples.md](references/formatting-examples.md)：格式化润色示例（可选）
- [references/humanizer-zh-patterns.md](references/humanizer-zh-patterns.md)：**默认去 AI 痕迹与人味化规则**（论文润色与审查共用）
- [references/humanizer-inspiration.md](references/humanizer-inspiration.md)：人味化与 AI 痕迹检测增强参考（推荐 Pass 顺序、检测层次、检查清单、速查表；执行改写或 Part C 时查阅）
