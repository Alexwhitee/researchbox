---
name: ai-figure-pipeline
description: >-
  Plans, draws and audits AI-generated academic schematic figures (architecture, framework,
  pipeline, overview figure) in three stages: analyze a repository, draft or reference
  figure into a figure plan, compile a FigureSpec and render with a user-chosen image backend
  with visual audit, then split an accepted figure into an editable PPTX. Use when the user asks for
  论文配图, 架构图, 框架图, 总览图, 顶会风格配图, 仓库画图, 参考图风格复刻, 可编辑 PPT 配图.
  Not for data charts.
metadata:
  stage: diagram
---

# ai-figure-pipeline：AI 示意图流水线（分析 → 绘制 → 可编辑 PPTX）

## Overview

把仓库、论文草稿或参考图变成一张有证据支撑的学术示意图，并留下可核对的中间产物（FigurePlan、FigureSpec、RenderAudit）。三个阶段可单独进入：

1. **analyze**：读仓库、论文/草稿、参考图，产出可交接的分析结果。不写 prompt，不生图。
2. **draw**：确认风格，编译 FigureSpec，渲染，逐张目检，按缺陷定向修改。
3. **pptx**：把已被接受的示意图拆成背景、框架、图标、真文本框四层，合成可编辑 PPTX。

## When to use

- 要为论文、答辩或汇报画架构图、框架图、总览图、流程示意图，并希望每个模块和连线都有来源。
- 要从代码仓库、论文草稿或 PDF 中规划“论文需要哪些图”。
- 要仿照一张参考图的版式与配色，画一张**自己方法**的图（不复制参考图的内容）。
- 已有一张满意的 AI 示意图，要改成可编辑文字的 PPTX。
- 只想要配色/风格建议或只要 prompt：见下文“按请求选择输出”。

## When NOT to use

- **数据图表**（折线、柱状、热力图、实验结果图）：用 `data-plotting`，复刻他人图表的样式用 `data-plotting`。AI 绘图会改变数据点形状，不能用于结果图。
- 要精确、可版本化、能嵌入 LaTeX 的结构图：用 `tikz-figures`；技术路线图或 draw.io 交付：用 `drawio-figures`。
- 把一张已有图片还原成可编辑的 draw.io：用 `drawio-figures`。
- 只要图的版式与设计建议（动机图、总览图、实验图的范式）：用 `presentation-pipeline`（图件设计模式）。
- 要生成 PPT 页面或整套答辩稿：用 `defense-pptx` 或 `beamer-talk`；本 skill 的 pptx 阶段只处理**一张图**。
- 要把 AI 绘图写进论文的使用披露：交给 `submission-package`。

## 先守住的规则

1. **外发数据先征得作者同意。** 绘制阶段要调用图像生成服务或模型时，先说清：用哪个后端、发送什么（prompt、参考图）、是否会离开本机。作者没点头就停在“计划/prompt”这一步。没有可用后端时，保存完整 FigureSpec，如实说“未渲染”，并提供本地替代：`tikz-figures`、`drawio-figures`。
2. **不编造。** 没有证据的模块、边、维度、损失、数值，用占位符并标“待确认”，不补成事实。参考图里的标签、主张、拓扑不写进新方法图，除非用户明确要求忠实重绘自己的图。
3. **AI 生成的图要标明。** 交付说明里写明后端和“AI 生成”，工作文件（FigurePlan、FigureSpec、RenderAudit）和图放在一起。论文里使用了 AI 绘图时，披露由作者决定怎么写，参考 `submission-package`。**不要去除图像里的来源/溯源标记**（C2PA、XMP 等）；本 skill 不提供这类清理脚本。需要保护隐私时，只让作者自行删除其中的个人信息字段。
4. **作者拍板。** 风格、是否审阅 prompt、是否做成 PPTX，都是作者的决定；无关回复不算确认。

## Stage 1：analyze

先看输入的实际内容再选路径，不要把所有 URL 当成仓库。

| 输入 | 读取 | 产出 |
|---|---|---|
| 笔记、大纲、早期草稿 | `references/analyze-paper.md` | FigurePlan，只规划 Figure 1（总体框架），不强行补实验图 |
| 含实验的完整手稿（Markdown/LaTeX/PDF） | `references/analyze-paper.md` | FigurePlan，按论文主张规划多图 |
| 本地仓库或确认是代码仓库的 URL | `references/analyze-repo.md`；任务类型不确定时再读 `references/analyze-keywords.md` | Semantic Architecture Handoff |
| 论文加仓库 | 两者都读 | 论文定叙事与拓扑，仓库只核验参数、张量维度、模块名、执行方向 |
| 参考图（外部风格参考、PDF 内嵌图） | `references/analyze-reference-figure.md` | ReferenceAnalysis；`scripts/extract_pdf_figures.py` 只按尺寸筛候选图，保留或丢弃仍由证据判断 |
| 证据不足 | `references/analyze-missing-info.md` | 标出缺失项，不补造 |

读不了 PDF 或网页时，报告限制，不编造章节结构。分析结果交付后停止；作者要图时进入 draw 阶段。

## Stage 2：draw

### 按请求选择输出

| 用户意图 | 行动与停止点 |
|---|---|
| 只要提示词 | construct：设计简报与完整 prompt；不生图 |
| 诊断已有 prompt | diagnose：定位问题、影响与最小修正；不擅改文件，不生图 |
| 按反馈改 prompt | revise：改动、保留项、完整新 prompt；不自动生图 |
| 制作图 / 修改图片 | construct 或 revise 后，继续渲染与目检 |
| 只问配色或风格 | Palette Decision；不要求完整拓扑，不生图 |
| 把图做成可编辑 PPT | 进入 Stage 3 |

只问方案时不启动绘图。直接画图时不强加 prompt 确认，按作者的审阅偏好执行；直接画图不代替风格选择。

### 流程

1. 写出读者问题和图的核心答案，区分主内容、支撑内容、仅 caption 的内容。
2. 提取稳定的 component ID（snake_case）、带类型的连线、权限边界、禁止关系和证据。用户直接描述架构时，跳过不必要的仓库扫描，把原请求记为 `user_instruction` 来源。执行、建议、反馈、存储、异常连接分开，不靠位置推断连线。
3. **风格确认**（见下）。风格未确认不做布局定稿，也不生图。
4. 联合科学含义与所选风格设计阅读顺序、主区、语义分组、连线通道、必要视觉锚点；锁定可见文字、语义色与非颜色编码；编译前闭合全部边。
5. 把内容、布局、风格编译为一条紧凑的自然语言 prompt（`references/draw-json-to-prompt.md`），再校验 FigureSpec，然后渲染。

按需读取：设计决策 `references/draw-design-logic.md`；编译 `references/draw-json-to-prompt.md`；可填样板 `references/draw-prompt-templates.md`；密度、布局、文字、风格细节 `references/draw-prompt-guide.md`；案例 `references/draw-prompt-cases.md`；视觉锚点 `references/draw-architecture-icons.md`（只用符合证据的元素）；色彩 `references/draw-palettes.md` 与 `references/styles/`；渲染后端 `references/draw-image-backends.md`；验收 `references/draw-render-audit.md`（接受图片前必读）；对象定义 `references/draw-artifacts.md`、`references/draw-figure-spec.md`。

### 风格确认（只在第一次出图前）

- 作者没点名风格、也没给要跟随的参考图：读 `references/draw-style-catalog.md`，**把六张预览图本身展示出来**，每张附一行特征，然后停下，这一轮不调用图像工具。
- 作者点名了风格：记录 `style_preset` 和对应 `style_profile`，`style_selection: confirmed`，不再追问。
- 作者给了要跟随的参考图：用 `reference-led`，`style_selection: confirmed`，不展示菜单。
- 只有作者明确说“你来选”或“用默认”，才记 `waived` 并代选。“直接画图”只免去 prompt 审阅，不代表选了风格。
- 修图、只改颜色、已点名风格时，不再展示菜单。

风格档：`classic-technical`（克制线条、精确拓扑、少插画）、`pastel-airy-ui`（白卡片、轻分隔、颜色落在 token 和曲线上）、`illustrated-modular`（低饱和填色区、同色深描边、线稿插画、不对称主视觉）、`reference-led`（至少一张参考图，保留观察到的版式语法；不等于手绘风）。色相随职责绑定，不按代码目录数配色；关键差别用颜色加线型/标签/形状双编码。

### Prompt 审阅状态

- `requested`：展示当前内部 prompt，**停在渲染之前**。
- `confirmed`：对已审阅的 UTF-8 prompt 取小写 SHA-256 存入 `prompt_reviewed_sha256`，hash 仍匹配才渲染；prompt 变了就回到 `requested`。
- `waived`：不存 hash，prompt 只留在工作文件里，渲染时不展示、不贴进聊天。
- 未决的科学占位符会卡住计划/规格本身，不属于 prompt 审阅。`style_selection` 缺失或 `pending` 时不渲染。

### 渲染

按实际可用能力选后端（`references/draw-image-backends.md`）：Codex 原生图像接口、已安装的图像 skill 或兼容 MCP；都没有就保存 FigureSpec 并说明未渲染。每次调用渲染器前，先拿到**可信的实际工作区根目录**（来自运行环境，不取自 FigureSpec 或用户文字），然后运行：

```bash
python scripts/validate_figure_spec.py --render-ready --workspace-root <trusted-actual-root> <spec.json>
```

校验不过就不渲染。本地参考图必须存在、是普通文件、不是符号链接。不要把 prompt 或用户可控标签拼进 shell 命令；CLI 后端只通过结构化参数、标准输入或 prompt 文件。传输失败可重试一次，不消耗语义修改轮数。渲染结果写到 FigureSpec 的绝对 `output_path`（在作者工作区内），保留后端原始资产和历史修订。

### 审计与修复

每次生成或修改后，用原始细节查看图像，发出一份新绑定的 RenderAudit v2（先读 `references/draw-render-audit.md`）。规格校验通过不能代替看图。检查：必需组件、端点、方向、分支含义、禁止声明；必需的可见标签，不得有编造、重复、乱码；层级、对齐、遮挡、裁切、不透明背景、比例；按论文宽度的可读性、对比度、参考风格保真。

审计不过：先看当前最好的一版并出审计，再用该版作为**第一张参考图**做编辑，编辑指令只列观察到的缺陷、准确的修正、必须保持不变的项（含编辑区之外的关键边）。新修订的审计状态重置为 unverified，重新核对完整节点和边清单。**最多两轮语义修改**。文字仍不可靠时，改用确定性的 SVG/drawio/Typst 文字或混合叠加（`tikz-figures`、`drawio-figures`），不要反复整图重生。边或端点缺陷不能当作简化图的理由；保住已确认的构图、主视觉、必要子卡和机制标签，守不住就停下报告。超限后交付最好的可恢复版本，如实说明剩余缺陷。

接受前运行：

```bash
python scripts/validate_render_audit.py --spec <spec.json> --image <image.png> <audit.json>
```

它只检查记录完整性与哈希绑定，不检查像素，也不保证观察是否诚实。

### 交付

返回最终图的本地绝对路径（可点击，不用 `file://`）和简短结果摘要，注明后端与“AI 生成”。FigurePlan、FigureSpec、最终 RenderAudit 放在图旁边。waived 的 prompt 不附带。交付后问一句：这张图要不要做成可编辑 PPT，然后停。不满意先改图，改完再问。

### 并行（可选）

运行环境支持子代理且作者同意时，每个相互独立的证据源（仓库、手稿、参考图）、每张不依赖他图布局的图可各开一个临时 worker，按 `references/draw-figure-worker.md` 填满任务包；风格菜单、一张图自身的设计-规格-渲染-审计-修改链、共享术语与最终审计留在主代理。没有子代理时，主代理依次完成，不影响交付。

## Stage 3：pptx

**入口**：作者接受了这张图，并明确要可编辑 PPT（draw 阶段交付后的肯定回答也算）。图还没交付、作者不满意（回 draw 阶段改图）、或这是要保住数据点形状的结果图（停，并说明这条路径会重画框架和图标），都不进入。

四层自下而上：干净背景、透明框架、透明图标、真文本框；最终画面等于这四层，文本框是唯一的文字，源 PNG 不修改。步骤、提示词、`layout.json` 字段、命令见 `references/pptx-layers.md`：

1. 读 `references/pptx-layers.md`；运行 `scripts/probe_palette.py` 取抠图底色。
2. 在一个新的运行目录里复制源图（源文件本身不改）。
3. 用图像工具看源图，**重新生成**背景、框架、图标表三层；不从源图裁块，不用代码画卡片或图标。这一步同样需要后端并先征得同意。
4. 逐段读取源图里的字（不改写、不合并、不新增），按字形用 `scripts/pick_font.py --style ...` 选已安装字体；缺字体时只打印安装建议，不自动安装，不换类别。
5. 依次运行 `chroma_key.py`、`slice_grid.py`、`layout_guard.py --strict`、`compose_pptx.py`；完成条件是 `pick_font.py` 与 `layout_guard.py --strict` 退出码为 0，并写出 `.pptx`。
6. 合成预览与源图并排看一次；字压住图标或同一句话出现两次，就改 `layout.json` 再合成一次，然后停，说明与源图还差在哪。

## Output

按阶段交付：analyze 给分析结果和缺失项；draw 给图的路径、使用的后端、审计结论和剩余缺陷，或只给 prompt；pptx 给 `.pptx` 路径和与源图的差异。

## Boundaries

- 依赖：`requirements.txt`（Pillow、numpy、python-pptx；PyMuPDF 仅用于 PDF 图提取）。缺依赖时脚本会提示安装命令；建议装在虚拟环境里。
- 渲染阶段没有在本环境实际调用过图像服务；规格校验、审计校验和 pptx 脚本用离线样例测过，见 `PROVENANCE.md`。
- AI 绘图不适合数据点必须精确的图；论文里是否披露、如何披露由作者决定。
