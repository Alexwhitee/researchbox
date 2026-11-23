---
name: drawio-figures
description: >-
  Generates editable Draw.io (diagrams.net) XML for technical roadmaps, research
  frameworks and talk or thesis schematic figures from a text description, then
  validates the XML structure and exports a preview when the draw.io CLI is available.
  Also rebuilds a reference diagram image into an editable .drawio file, and draws
  publication-style flowcharts as SVG or PDF. Use when the user asks for 技术路线图,
  研究框架图, 汇报配图, draw.io 图, .drawio 文件, 图片还原成可编辑图, 画流程图, SVG 转 PDF.
metadata:
  stage: diagram
---

# Draw.io 配图（drawio-figures）

## Overview

从作者给的文字（研究背景、问题、方法、章节安排）直接写出**可在 app.diagrams.net 里继续编辑**的 `.drawio` XML：分层技术路线图、同心嵌套、流水线链条、侧栏加中心、总论展开归纳，等等。写完先用 `scripts/validate_drawio.py` 做结构检查（Windows 和 Linux 都能跑，不需要 draw.io 应用），再在有 draw.io 桌面端时导出预览图。

draw.io 的价值在装饰性和可拖拽编辑。内容简单（三个阶段四个模块）的图，用 TikZ 更合适，见下面的取舍规则。

本 skill 有三个模式：**文字生成**（本文主流程）、**图片重建**（`references/drawio-reconstruction.md`）、**SVG 流程图**（`references/svg-flowchart.md`，节点加连线转成规整的 SVG，可导出 PDF 给 XeLaTeX）。

## When to use

- 已经有一张图片（示意图、架构图、幻灯片、截图），要还原成可编辑的 `.drawio`：读 `references/drawio-reconstruction.md`，按它的流程做。
- 要把一组节点和步骤画成论文风格的 SVG 流程图，或 SVG 转 PDF：读 `references/svg-flowchart.md`。
- 毕业论文或开题的技术路线图、研究框架图、研究内容总览。
- 汇报、答辩幻灯片里要自己继续拖拽调整的示意图。
- 用户明确要 `.drawio`、draw.io、diagrams.net 文件。
- 需要渐变横幅、竖排分区标签、虚线分组、编号圆、技术标签胶囊这类装饰性元素。

## When NOT to use

- 不确定该画什么图、图该讲什么：用 `presentation-pipeline`（图件设计模式）。
- 要嵌进 LaTeX 的精确结构图、带公式或嵌入热力图的方法图，或内容很简单（层级少于 4 层、模块少）：用 `tikz-figures`。
- 按数据画统计图，或复刻论文里的统计图：用 `data-plotting`。
- 用图像生成模型出示意图：用 `ai-figure-pipeline`。
- 把图放进幻灯片：用 `beamer-talk` 或 `defense-pptx`；要把一张 AI 生成的示意图拆成可编辑 PPT：见 `ai-figure-pipeline`。

## Core procedure

### 1. 判断值不值得用 draw.io

用 draw.io 的门槛（不满足就建议改用 `tikz-figures`）：层级数至少 4；至少 5 种视觉元素（渐变标题胶囊、竖排分区标签、空心描边字、虚线分组、3D 圆柱体、树状连线、卡片内技术标签、编号圆、深色横幅、箭头形框、汇聚箭头）；布局至少 3 级（分区标签、内容卡片、卡片内子元素）；连线至少 2 种（如实线数据流加虚线反馈）。用户明确要 draw.io 时照做，但把这个判断说一句。

### 2. 先写“画图指令”，再写 XML

不要心里想好就写代码。先列出，并让作者看到：

- **论文领域和配色方案**：A 学术蓝灰（计算机、系统、工程，默认）、B 粉紫渐变（AI、数据科学）、C 翠绿自然（物联网、农业、环境）、D 科技深色（安全、密码学）。整图只用一套，最多 3 种主色，强调色只给 1 到 2 个核心元素。作者给了颜色偏好或参考图就以它为准。同心嵌套图用 ColorBrewer 单色渐变。
- **版面模式**：A 三层横向分区、B 3D 透视倒金字塔或同心嵌套、C 流水线链条、D 侧栏加中心嵌套、E 总论展开归纳、F 分层技术路线图（论文最常用）。
- **每个节点的文字和归属**，逐条来自作者的材料，不替作者补内容；缺的信息问作者，不编。
- **连线的出入点**：每条线的 `exitX/exitY/entryX/entryY`，哪些是实线数据流、哪些是虚线反馈。

模式细节、配色色值、style 速查、XML 骨架见 `references/layout-modes.md` 和 `references/palette-and-styles.md`。

### 3. 写 XML

关键规则（完整清单在 `references/connectors-and-validation.md`）：

- **z-order 由定义顺序决定**：先写区域背景，再写连线，最后写节点和文字。背景写在连线之后会把箭头盖住。
- **同一行模块的 `y` 必须完全相同**，水平箭头才是水平的；上下对齐的两个框连线必须是垂直直线。
- **节点宽度** 至少文字估算宽度加 20 px（英文约 7 px 每字符，中文约 14 px 每字符），长标签加 `whiteSpace=wrap;html=1;`；字号不小于 11。
- **分组之间间距** 不小于 60 px（推荐 80 px）；跨分组连线的拐点放在间距里；反馈回路走分组框外侧。
- 渐变用 `fillColor` + `gradientColor` + `gradientDirection`，不能用 CSS 渐变。
- 竖排标签从上到下阅读：用 `rotation` 或每字换行，不要让读者歪头；论文总标题放在最顶部。
- 太短的箭头（间距小于 30 px）直接删；箭头尖到目标框留至少 8 px（`targetPerimeterSpacing=8`）。
- 文件保存为**未压缩** XML，否则验证脚本无法检查。

### 4. 验证和预览

```bash
python scripts/validate_drawio.py figure.drawio            # 结构检查，退出码 0 / 1 / 2
python scripts/validate_drawio.py figure.drawio --strict   # 警告也算失败
python scripts/export_preview.py figure.drawio             # 需要 draw.io 桌面端和 pdftoppm
```

验证脚本检查：XML 合法、id 唯一、父节点和连线端点存在、尺寸为正（这些是错误）；同级节点重叠、文字溢出、字号过小、背景写在连线之后、近水平但有偏差的连线、分组间距不足（这些是警告）。**它不能判断美观**。

`export_preview.py` 在缺少 draw.io 命令行或 `pdftoppm` 时会明说缺什么并以退出码 2 结束，不产出预览。此时必须如实告诉作者“这张图没有渲染过、没有视觉验证”，不能说看起来没问题。有预览时逐项对照 `references/delivery-and-scoring.md` 的六个维度（完整性、准确性、布局、视觉花样、配色、文字可读）自评，总分不到 30 或有缺陷就继续迭代，每次说明改了什么，针对扣分项最小改动。作者给了截图反馈就优先修截图里指出的问题。

### 5. 交付

`.drawio` 源文件；预览 PNG（如果导出过）；一行说明：选了哪套配色和版面模式、做了哪些假设、验证状态（结构检查通过 / 已渲染 / 未渲染）。

## Output

`.drawio`（未压缩 XML，可在 app.diagrams.net 打开编辑），可选预览 PNG，假设与验证状态说明。HTML/SVG 预览不是必须交付物；若作者要网页预览，用 `references/html-svg-preview.md`，并让 HTML 与 `.drawio` 使用同一套色值。

## Boundaries

- 图里的每个文字、数字、模块归属都来自作者提供的材料；不编造研究内容、阶段、课题或数据，缺信息就问，示意性内容要标为“示意”。
- 复刻他人论文里的图只用于学习或重画作者自己的图，不当作新图提交。
- 本地处理，不上传论文内容；不依赖任何外部服务。
- 学校或会议对图的尺寸、字体、配色有要求时，以那份规范为准。
- 本 skill 不会自动安装 draw.io 或 poppler，缺失时只提示。

## 参考资料（按需加载）

| 触发 | 文件 |
|---|---|
| 选配色、查 style 片段 | `references/palette-and-styles.md` |
| 选版面模式、最低复杂度标准、XML 骨架 | `references/layout-modes.md` |
| 写连线、做结构验证、自检清单 | `references/connectors-and-validation.md` |
| 交付物、六维度评分、迭代 | `references/delivery-and-scoring.md` |
| 要 HTML/SVG 预览，或在 draw.io 里近似 3D 圆柱体、空心字、箭头形框 | `references/html-svg-preview.md` |
| 看成品长什么样 | `assets/examples/`（两张参考效果图，一个最小可通过验证的 `.drawio` 和一个故意写坏的样例） |
