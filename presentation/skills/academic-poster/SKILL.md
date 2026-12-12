---
name: academic-poster
description: >-
  Plans and builds an academic poster: one-sentence claim, section plan, text budget check,
  figure-first layout, and an editable PPTX poster generated from a JSON spec, with a
  number/equation trace check against the paper. Use when the user asks for 学术海报, 会议海报,
  poster 制作, 海报版面, 海报内容怎么取舍, a conference poster made from a paper, or wants
  poster sections, text density and figure priorities decided.
metadata:
  stage: poster
---

# academic-poster：学术海报

## Overview

海报是一个视觉论证：一个中心主张、少量文字、以图为主。本 skill 做三件事：把论文或工作内容压成海报版块；检查文字量；生成可编辑的 PPTX 海报。LaTeX 海报只提供未验证的骨架。会议的尺寸和规格要求本 skill 不假设，以征稿通知为准。

## When to use

- 要做会议海报、答辩展板、院系成果展示海报，材料是一篇论文或一项工作。
- 不确定海报该放什么、文字多少、图怎么排。

## When NOT to use

- 做幻灯片：单篇论文用 `beamer-talk`，要套模板的 `.pptx` 用 `defense-pptx`，中文学位论文 XeLaTeX 工程用 `beamer-talk`。
- 海报里要画新图：`data-plotting`（数据图）、`tikz-figures`、`drawio-figures`、`ai-figure-pipeline`，图型选择用 `presentation-pipeline`（图件设计模式）。
- 内容还没有论文可依据：先写论文或综述（`paper-writer`、`literature-review-zh`、`literature-review-zh`（深度调研模式））。

## Core procedure

1. **澄清。** 场合与读者、会议的海报要求（尺寸、横竖版、二维码、截止日期）、可用材料（论文、图、数据，可选 `paper-deep-reader` 精读目录）。会议要求由作者提供，不凭记忆套用。
2. **定主张与版块。** 写一句话主张；规划 5 到 6 个版块，每块只回答一个问题；局限写一句。规则见 `references/poster-design.md`。
3. **写海报文案。** 写 `poster-copy.md`（格式见 `assets/example/poster-copy.md`：`## 版块`、`- 要点`、`Figure: 路径 | 图注`、`Takeaway: 主张`）。内容只取自论文或作者的结果。

   提供精读目录时，先按下方规则复用素材，并在图注中保留原图号和 PDF 页码。

4. **文字预算。** `python scripts/poster_budget.py --copy poster-copy.md`；逐条处理提示，常见是文字过多、缺图、缺主张。阈值是经验值，可用参数调整。
5. **生成版面。** 把文案转成 `poster.json`（样例 `assets/example/poster.json`），运行 `python scripts/build_poster_pptx.py --spec poster.json --out poster.pptx`（`--size A0-landscape`、`A1-portrait`、`36x48in` 等）。缺图会生成带标签的 `PLACEHOLDER` 框而不是配图；文字放不下会报 `FIT WARNING` 并退出码 1，此时缩短文字，不再缩字号。
6. **溯源检查（必做）。** `python scripts/check_trace.py --slides poster.pptx --source <论文.tex/.md/.pdf>`；找不到出处的数字逐个处理，脚本不替作者改。
7. **看真实渲染。** 在 PowerPoint 里打开检查；Windows 上可用 `defense-pptx` 的 `export_pptx_png.ps1` 导出 PNG 看整体。没有渲染就如实说明未做视觉检查。
8. **交付前。** 按 `references/poster-design.md` 第 6 节做印刷前检查；作者确认终稿。

### 复用精读素材

- 读取精读目录中的 `assets/visual_manifest.json` 和 `source_map.json`。同时提供原 PDF 时，先核对 PDF 的 SHA-256 与清单的 `source_sha256`。摘要缺失或不符时，用当前 PDF 重新取图和核对证据。
- 按清单的 `id`、`page` 和 `caption` 找图。只使用视觉核验为 `complete` 或 `externally-verified`、`crop_review_required` 为 `false` 的 `selected_asset`。路径相对清单所在目录解析，解析后必须是该目录内实际存在的文件。单图缺失或未核验时，只从原文补取该图。原文不可用时用占位框。
- 用 `source_map.json` 的证据定位回查数字、结论和适用范围。溯源检查继续使用原论文或作者提供的可核验结果；缺少可核验证据的数字和结论留待补证。

## Output

`poster-copy.md`、`poster.json`、`poster.pptx`、预算与溯源检查结果；需要 LaTeX 时给出 `references/latex-poster.md` 的骨架并说明未经验证。

## Dependencies and limits

- `poster_budget.py` 只用标准库；`check_trace.py` 读 `.pptx` 需要 python-pptx，读 PDF 需要 PyMuPDF；`build_poster_pptx.py` 需要 `python-pptx` 和 `Pillow`。见 `requirements.txt`，缺失时会提示安装。
- 自动版面是规则排版（按内容量分配栏高），不是设计师水平的排版；生成后在 PowerPoint 里手调是正常流程。
- 本 skill 的来源材料很薄（见 PROVENANCE.md），文字预算和字号规则是经验值，不是会议规定。

## Boundaries

- 图和数字取自论文或作者的数据，原样呈现；缺图用占位框，不编造数据、不放无关配图。
- 不假设任何会议的海报规格；不确定时让作者给出征稿通知的原文。
- 终稿由作者确认。
