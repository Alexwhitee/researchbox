# plot-from-image：从图片复现数据图

> Merged skill. This file was the `SKILL.md` of `plot-from-image` before it was merged into `data-plotting`.
> Paths such as scripts/, references/ and assets/ are relative to the `data-plotting` skill root.
> Original trigger: Rebuilds a plot from an image as editable matplotlib code: measures aspect ratio, detects fonts, spines, ticks, colors and special elements, maps the figure to one of 8 prebuilt paper styles or builds a new style, and iterates against the original. Use when the user uploads a figure and asks 复刻这个图, 照着这个图画, 画成可编辑的 matplotlib 代码, reproduce this plot, match this figure, for redrawing the author's own figure or learning a style.


## Overview

分析一张数据图截图的比例、字体、边框、刻度、配色、网格和特殊元素，匹配到 8 套预置风格之一，或从零写脚本，逐项对照原图迭代，最后得到可编辑的 matplotlib 脚本。

## When to use

- 用户上传论文数据图或截图，要复现或重画成可编辑代码。
- 要照某张图的风格画自己的数据（先复现风格，再换数据）。

## When NOT to use

- 用户已有数据，只想选图型和规范出图：回到 `SKILL.md` 的主流程。
- 示意图、架构图、流程图的重建：用 `drawio-figures` 或 `tikz-figures`。
- 把别人的图当作自己的结果使用。复现用于学习风格或重画作者自己的图，数据点必须来自作者自己的数据。

## Core procedure

1. **量比例。** `python -c "from PIL import Image; im=Image.open('fig.png'); print(im.size, im.size[0]/im.size[1])"`，令 `figsize` 的宽高比与原图一致。
2. **匹配预置风格。** 见下表；匹配就读 `assets/styles/references/<风格>.md`，改 `assets/styles/scripts/<脚本>`。
3. **不匹配则逐项分析。** 读 `references/reproduction_guide.md`：字体族（衬线或无衬线、是否 LaTeX）、边框（L 形或四边）、刻度方向、配色（tab10 或自定义）、网格、inset、折断轴、雷达网格、注释框。
4. **写脚本并迭代。** 运行、对照原图、修比例和颜色，直到下面清单全部通过。
5. **数据来源。** 从图中读出的数值只是近似，必须标注为“读图估计”并告知用户精度有限；用户有原始数据时以原始数据为准。

对照清单：宽高比一致；字体族正确；颜色与原图相差约 10 RGB 以内；边框样式一致；刻度方向一致；网格一致；图例位置一致；标注与标签位置一致。

## 风格对应

| 图形特征 | 风格 | 脚本 |
|---|---|---|
| 配对柱加增益箭头 | `bar_paired_delta` | `bar_memevolve.py` |
| 分组柱、斜线填充、柱顶数值 | `bar_grouped_hatch` | `bar_spice.py` |
| 折线加置信带 | `line_confidence_band` | `line_selfdistill.py` |
| 折线加垂直断点线或参考线 | `line_training_curve` | `line_aime.py` |
| 损失曲线加局部放大 | `line_loss_with_inset` | `line_loss_inset.py` |
| 聚类散点加注释框 | `scatter_tsne_cluster` | `scatter_tsne.py` |
| 折断 X 轴散点 | `scatter_broken_axis` | `scatter_break.py` |
| 多边形雷达图 | `radar_dual_series` | `radar_dora.py` |
| 逐类别 IoU 色阶表 | （独立脚本） | `scripts/classwise_iou_table.py` |

## 经验要点

- 训练曲线先做 EMA 平滑（alpha 0.95 到 0.97）再画，而不是画原始噪声。
- 雷达图标签半径取 1.10 到 1.15。
- inset 按原图左右面板像素比设置 `add_axes` 宽度。
- 折断轴用两个子图，`wspace=0.05`，折断符号只放在底部边框。
- t-SNE 注释框边框统一深色，底色用簇颜色并设 alpha 约 0.28。
- 置信带用 `fill_between`，alpha 0.18 到 0.22，颜色同折线。

## Output

可运行的 matplotlib 脚本、渲染出的 PNG、与原图的差异清单，数据来源说明（读图估计还是用户原始数据）。

## 依赖

`requirements.txt`：matplotlib、numpy、Pillow、scipy。预置脚本的示例数字取自原论文，仅演示版式；脚本默认输出到当前目录，检测到 `latex` 才启用 `text.usetex`。

## Boundaries

- 不把读图得到的近似数值当作精确结果发表。
- 不复现他人图片用于冒充原创成果。
- 示例数字不得留在最终图中。
