---
name: tikz-figures
description: >-
  Writes, edits and verifies TikZ/LaTeX figures for papers, theses and slides: reuses
  a bundled library of icons, editable templates and layout skeletons, writes new
  figures by construction (relative positioning, fit, node anchors), and runs static
  lint plus compile and overlap checks. Use when the user asks for LaTeX 配图, 画架构图,
  TikZ 流程图, TikZ 图, 修 TikZ 排版/对齐/箭头, 中文图渲染成色块, tikz diagram or latex figure code.
metadata:
  stage: diagram
---

# TikZ 配图（tikz-figures）

## Overview

把论文里的系统架构、流程、方法示意转成**编译干净、改一处不崩**的 TikZ 代码，直接 `\input` 进论文或做成 standalone。三条来源合在一起：

- **库复用**：`assets/library/` 里有 61 个图标、9 个可编辑模板（带 `edit_contract`）、3 个完整示例。
- **复杂配图**：`assets/snippets/` 里有 21 个手工精雕的片段（带预览 PNG）和 6 个整图骨架，用于嵌入热力图、曲线、参数表、公式的高信息密度图。
- **写对的地基**：按构造写布局（相对定位、`fit`、节点 anchor 连线），加 8 条硬约束和一个静态检查入口 `scripts/lint.py`。

默认输出 TikZ，浅色底。要 draw.io 的可编辑图，转 `drawio-figures`。

## When to use

- 画论文/毕业论文的架构图、流程图、方法总览、模块图，要嵌入 LaTeX。
- 找现成 TikZ 图标或模板并改成自己的内容。
- 修已有 TikZ 的排版、对齐、溢出、箭头错位，或中文标注渲染成色块、`Missing character`。
- 审一段 TikZ 代码是不是“坐标凭感觉”写的、改一处会不会崩。

## When NOT to use

- 不知道该画什么图、图该讲什么：用 `presentation-pipeline`（图件设计模式）（动机图 / 总览图 / 实验图的设计范式）。
- 要可编辑的 draw.io / diagrams.net 文件，或汇报用的技术路线图：用 `drawio-figures`。
- 手里已有一张图片，想重建成可编辑 Draw.io：用 `drawio-figures`。
- 按数据画柱状图、折线图、热力图等统计图：用 `data-plotting`；复刻论文里的某张统计图：用 `data-plotting`。
- 想用图像生成模型出示意图：用 `ai-figure-pipeline`。
- 只要一张独立的流程图 SVG 或 PDF，不嵌进 LaTeX 源码：用 `drawio-figures`。
- 把图放进幻灯片并排版：用 `beamer-talk` 或 `defense-pptx`；整套汇报流程见 `presentation-pipeline`。

## Core procedure

### 0. 起手判断（不超过 2 到 3 个问题）

先自己看工作区（有无 `.tex` 工程、模板类、已有图），能判断的不问。只在会改变图的**结构或身份**时才问，并给出具体选项（如“Transformer：encoder-only、decoder-only 还是 encoder-decoder？”）。有合理默认的就直接决定，交付时一句话写明假设：“假设：浅色配色、单栏宽度、4 层，要改告诉我。”

确认三件事：图要讲的**一个结论**、版面宽度（单栏 / 通栏 / 幻灯片）、是否含中文（决定用 `xelatex` + ctex/fontspec）。

### 1. 选路径

| 路径 | 什么时候 | 做法 |
|---|---|---|
| **库复用** | 图标、常见架构（神经网络、编码器解码器、训练流水线、系统框图、流程图、MCP 栈） | `python scripts/find_library.py "关键词"`，选定后 `--id <id> --show` 读 `edit_contract`，`--copy <项目目录>` 复制到用户项目里再改**副本**，绝不改 `assets/library/` |
| **骨架 / 片段** | 要信息密度高的会议风格总览图（嵌入热力图、曲线、参数表、公式） | 复制最接近的 `assets/snippets/example-skeleton-*.tex`，改内容不动布局常量；不够时从 `assets/snippets/README.md` 的预览图里选至少 3 个片段，按 `COMPOSITION-RULES.md` 拼 |
| **从零写** | 库里没有形态相近的 | 按 `references/by-construction.md` 的 5 条 idiom 写，从 `assets/tikz-template.tex` 起手 |

骨架与从零之间**让用户选**：骨架快、稳、一次过编译概率高，但版面受限于库里现有 6 个；从零上限高但迭代多，且最容易在“图里最新、无先例的那个结构”上出问题。先做贴合度预检（需要改几处拓扑：0 到 2 处推荐骨架，3 处以上或无相近骨架推荐从零），带着推荐去问。

### 2. 写 / 改代码：按构造布局

核心纪律（完整代码见 `references/by-construction.md`）：

1. 间距、列宽只定义一次（`\newlength` / `node distance`），到处引用。
2. 模块用 `right=of` / `below=of` 相对定位，不用 `at (x,y)` 手填。
3. 连线走节点 anchor（`(a.east) -- (b.west)`），不抄边界坐标。
4. 容器用 `fit`，标签用 `text width`（换行），不用 `minimum width`（撑大）。
5. 整体居中用 calc 中点，不手算。

改库里模板时：只改 `edit_contract` 里的 `parameters`，按 `operations` 的步骤做，保持 `invariants` 和 `node_naming`；颜色只用该来源自带的调色板名（库用 `otblue otorange otteal otpurple otgray`，骨架用自己的色），**同一张图不混两套**，不写内联 hex，不用 `blue`、`red` 这类 xcolor 名；图标和文字**分开放**（框用空节点，图标 `\pic` 放上半，标签文字单独节点放下半），框内边距至少 0.25 cm。

### 3. 检查：lint，编译，看图

```bash
python scripts/lint.py figure.tex          # 静态检查 + 编译 + Missing character + 重叠检测 + 密度建议
python scripts/lint.py figure.tex --no-compile   # 只做静态检查
```

退出码：0 无硬问题，1 有硬问题，2 环境或参数错误。没有 TeX 引擎时脚本会明说跳过了编译，此时的“干净”**只代表静态检查通过，不代表能编译**，交付时必须照实写。检查器只是地板：lint 通过后仍要**亲眼看渲染出的 PNG**，多数崩坏（区域重叠、边框切穿内容）静态检查看不见。

### 4. 视觉闭环与交付

每轮渲染后逐项对照 `references/visual-review-checklist.md`（18 项）。会议级总览图在交付前做一次**独立审查**：用一个不带生成上下文的视角，只拿渲染图和图契约去找语义缺陷（连线拓扑是否还在讲骨架原来的故事、标签是否残留旧主题）。已知的语义缺陷是阻塞项，不是“遗留问题”，必须修掉或交给用户拍板。

交付：`.tex` 源文件、渲染 PNG（如果编译过）、一行假设说明、编译状态（已编译 / 仅静态检查）。

## 必须遵守的硬约束（高频子集，全集见 `references/hard-constraints.md`）

- 中文节点不要 `rotate=90`，会渲染成不可读色块；所有中文标注保持水平。
- `\texttt{}` 只包纯英文代码。
- xelatex 对缺失字体**静默失败**：编译后必须 `grep "Missing character" *.log`，非 0 就是字体没解析（常见于 CJK）。
- 单段直线 `--` 不加 `rounded corners`；有弯折的路径加载 `\usetikzlibrary{bending}`。
- `(A.south) |- (B.west)` 在 A 的 x 落在 B 的 x 范围内时会穿过 B，用 waypoint 绕开或换 anchor。
- 短于 1.5 cm 的箭头用 `arrow short`。
- 默认浅色底，深色主题需要用户明确提出。
- 只用 TikZ（和 draw.io），不要用 matplotlib 替代；统计图转 `data-plotting`。

## Output

`.tex` 文件（standalone 可编译，或可 `\input` 的片段），渲染 PNG，假设说明，编译与检查状态。

## Boundaries

- 图里的数字、曲线、热力图如果代表真实结果，必须来自作者的数据；示意用的假数据要在图或注释里标为示意，不当结果呈现。
- 复刻别人论文里的图只用于学习或重画作者自己的图，不当作新图提交。
- 不上传论文或图到外部服务；所有处理在本地。
- 本 skill 不负责 TeX 安装。没有 TeX / `pdftoppm` 时只提示用户安装，不自动装；Python 依赖（见 `requirements.txt`）缺失时提示在虚拟环境里安装，不装到全局。
- 场景化版面规则（学校、会议模板）优先于这里的默认值。

## 参考资料（按需加载，未列出的不要读）

| 触发 | 文件 |
|---|---|
| 每次画图前 | `references/philosophy.md` |
| 要完整工作流 ⓪ 到 ⑦、模式 A/C 分流、④.5 视觉闭环、独立审查 gate | `references/workflow-detail.md` |
| 写代码前（任何 TikZ 图） | `references/by-construction.md`、`references/hard-constraints.md`、`references/lessons.md`、`references/visual-patterns.md` |
| 步骤 ① 画图指令（图契约、密度参考） | `references/step1-instructions.md` |
| 每轮视觉审查 | `references/visual-review-checklist.md` |
| 全局 TikZ 规则、配色 | `references/tikz-global-rules.md`、`references/tikz-colors.md` |
| 分层架构 / 时序 / 数据流水线 / 三栏映射 / 几何 | `references/layered-architecture.md`、`references/sequence-diagram.md`、`references/data-pipeline.md`、`references/three-column-mapping.md`、`references/geometry-math.md` |
| 图里嵌数据可视化 | `references/data-visualization.md`（片段见 `assets/snippets/`） |
| 结构化图规格（dot 自动布局） | `references/figure-spec.schema.md`，脚本 `scripts/dot-to-tikz.py`（需要 Graphviz） |
| 库的约定（调色板、命名、元数据） | `references/opentikz-design-guide.md`，`assets/library/reference/`（颜色、注释、布局速查） |
| 设计原则、常见图表类型与布局 | `references/design-principles.md` |
| 把用户已有 `.tex` 入库为新骨架（库维护，可选） | `references/skeleton-intake.md` |
| BAD / GOOD 对照与“编辑安全”证明 | `assets/by-construction-examples/README.md` |

## 脚本

| 脚本 | 用途 |
|---|---|
| `scripts/lint.py <file.tex>` | 一站式检查入口（Python 版，Windows 与 Linux 通用） |
| `scripts/find_library.py` | 在 `assets/library/catalog.json` 里搜索、查看 `edit_contract`、复制到项目 |
| `scripts/tikz-validator.py <file.tex>` | 编译前：微斜线、溢出、碰撞、箭头方向 |
| `scripts/tikz-design-linter.py <file.tex>` | 设计密度建议，不阻挡 |
| `scripts/pdf-overlap-checker.py <file.pdf> [--json]` | 编译后 PDF 坐标级重叠与线穿节点检测，需 PyMuPDF |
| `scripts/figure-diff.py <ref.png> <out.png>` | 复刻任务的 SSIM 与分区差异 |
| `scripts/tikz-path-router.py <spec.json>` | 连线很多时的 A* 避障路径，需 `pathfinding` |
| `scripts/dot-to-tikz.py <spec.json>` | 结构化规格经 Graphviz 自动布局生成 TikZ |

这些脚本当黑盒用，跑 `--help` 看参数，不必把源码读进上下文。
