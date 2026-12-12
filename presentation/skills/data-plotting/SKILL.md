---
name: data-plotting
description: >-
  Data-visualization consultant for papers, theses and talks: profiles the data first, picks the
  chart for the claim, blocks classic errors (means-only bars on small n, dual y-axes, pies,
  truncated axes, rainbow colormaps), then renders journal-grade matplotlib with a visual QA loop,
  or fills one of 8 ready paper styles with the user's own data. Also rebuilds an existing plot
  image as editable matplotlib code. Use when the user asks 画图, 数据可视化, 论文数据图, 用什么图好,
  误差棒, 显著性标注, 色盲配色, 矢量图导出, 多面板, R 绘图, 投稿图审查, 复刻这个图, or gives a CSV or a figure image.
metadata:
  stage: plot
---

# data-plotting：科研数据可视化顾问

## Overview

首要能力是判断该用什么图，其次才是绘制：先剖析数据，再按这张图要论证的观点选图型，主动拦截错误，最后按期刊规范出图并做视觉自检。只覆盖纯数据图（折线、柱状、散点、箱线/小提琴、热力图、误差棒、分布、相关性、多面板）。同时附 8 套现成的论文风格模板（`assets/styles/`），可直接填入用户数据。另有**图片复刻模式**：用户给一张已有的统计图图片，要画成可编辑的 matplotlib 代码时，读 `references/plot-from-image.md`（量比例、识别字体和刻度、映射到 8 套风格之一、对照原图迭代）。

## When to use

- 用户给了 CSV/Excel/DataFrame 说“帮我画”或“用什么图好”。
- 论文、学位论文、汇报需要数据图；已有草图但“达不到投稿要求”。
- 提到具体期刊规范、误差棒、显著性、色盲、矢量导出、中文方框、多面板。
- 用户点名某个预置风格（见下表），或要“用这个风格画我的数据”。
- 用户上传一张统计图图片，说“复刻这个图”“照着这个图画”：走图片复刻模式（`references/plot-from-image.md`），数据点必须来自作者自己的数据。

## When NOT to use

- 示意图、流程图、架构图：TikZ 用 `tikz-figures`，Draw.io 用 `drawio-figures`，AI 生成示意图用 `ai-figure-pipeline`，设计建议用 `presentation-pipeline`（图件设计模式）。
- 统计方法本身（检验选择、误差类型是否合适、报告是否完整）：用 `stats-audit`。

## Core procedure

受管课题先核对工作流 `status` 的有效 `evidence_scope`。按论断 ID 回查原始指标、统计口径、单位及种子覆盖。图注保留限缩条件和反例，受阻结果只作明确标注的观察，未验证论断不绘成实测值。登记图号和来源。范围失效时先重新核验。

多面板布局、R 绘图、期刊版式和出图终检进入 [期刊图模式](references/journal-figures/workflow.md)。图形摘要涉及生成式示意图时按该模式的授权与核验要求处理。

0. **问清论点。** 这张图要说服读者相信什么？用户没说就从上下文推断并明说假设。
1. **剖析数据。** `python scripts/profile_data.py data.csv --group group`：列类型、样本量、缺失、分布、异常值、分组 n、相关性、初步图型建议。核对列类型是否被误判、每组 n、是否偏态。
2. **选图。** 查 `references/chart_selection.md`：给出推荐、理由、1 到 2 个备选。维度过多就建议拆图。
3. **拦截错误。** 对照 `references/viz_pitfalls.md`（18 条）。需求会触发其中一条时先说明再给替代方案，尊重用户最终决定，但留下劝阻记录。n 很小还要画均值柱时，至少叠加每个数据点。
4. **查期刊规范。** `references/journal_specs.md`：栏宽、字号、DPI、字体。目标期刊不明就问一句。
5. **配环境。** `from setup_style import setup_style; setup_style(journal='nature', lang='en')`；中文用 `lang='zh'`（自动找 CJK 字体并修负号方框），找不到字体会给出安装提示。
6. **绘制。** 按 `references/plot_recipes.md` 的配方；或选下表的预置风格，复制 `assets/styles/scripts/<脚本>`，只替换脚本顶部数据区，读 `assets/styles/references/<风格>.md` 取精确参数。
7. **自检闭环。** 语义层（pitfalls）、形式层（`references/publication_checklist.md`）、视觉层：`visual_qa.render_preview` 出 PNG，`audit_layout` 查缺字、裁切、刻度重叠，再读图对照 `references/visual_review.md` 核对遮盖和对齐，回改重渲。
8. **导出。** `export_figure(fig, basename, formats=['pdf','svg','png'], size_inches=..., dpi=300, grayscale_preview=True)`，最后 `python scripts/check_figure.py --strict`。

## 预置风格（assets/styles）

| 风格 | 脚本 | 适用 |
|---|---|---|
| `bar_paired_delta` | `bar_memevolve.py` | 基线与方法配对柱加增益箭头 |
| `bar_grouped_hatch` | `bar_spice.py` | 多方法消融，主方法斜线填充 |
| `line_confidence_band` | `line_selfdistill.py` | 带置信区间的训练曲线 |
| `line_training_curve` | `line_aime.py` | 垂直断点线加水平参考线 |
| `line_loss_with_inset` | `line_loss_inset.py` | L 形边框加局部放大 inset |
| `scatter_tsne_cluster` | `scatter_tsne.py` | t-SNE 聚类加注释框 |
| `scatter_broken_axis` | `scatter_break.py` | 折断 X 轴，多 marker |
| `radar_dual_series` | `radar_dora.py` | 双方法多维雷达图 |

脚本里的数据是原论文的**示例数字**，只用于演示版式，换成用户数据后才能用作成图；若用户没提供数据，不得保留示例数字当作结果。输出默认写到当前目录；`text.usetex` 仅在检测到 `latex` 时开启。

## 硬性原则

1. 按最终尺寸出图（`figsize` 即论文中的实际尺寸），不在 Word/LaTeX 里再缩放。
2. 数据图用矢量（PDF/SVG），不用 JPEG。
3. 默认色盲安全配色加冗余编码（线型、marker），出灰度预览。
4. 最终尺寸下字号不小于 6 pt。
5. 有误差棒、阴影或箱线，图注必须写明误差类型、n、检验方法与校正、显著性符号含义。
6. 图中数据与用户提供的完全一致：不编造数据点、误差或基线；占位必须标注为占位。

## Output

数据剖析摘要、选图建议与理由、触发的拦截项、绘图脚本、导出文件（含灰度预览）、图注草稿（写明误差类型与 n，待用户确认）。

## 依赖与降级

`requirements.txt` 列出 matplotlib、seaborn、plotly、pandas、numpy、scipy、Pillow；SciencePlots、pypdf、kaleido 可选，缺失时降级并提示。缺必需包时先让用户在虚拟环境中安装，不要装进全局 Python。

## 参考

`references/` 七份文档按需读取，每份开头有目录。

## Boundaries

- 不做示意图、流程图、架构图。
- 显著性检验由用户给出方法，本 skill 只负责标注与图注完整性。
- 不夸大视觉效果，不通过截断坐标轴或选色制造差异。
