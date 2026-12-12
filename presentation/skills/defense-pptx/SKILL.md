---
name: defense-pptx
description: >-
  Builds, polishes and quality-checks editable PowerPoint (.pptx) thesis or project defense decks
  from a thesis PDF/LaTeX/Markdown project and a supplied school or lab PPTX template, keeping the
  template's cover, colours, fonts and navigation. Includes thesis context extraction, native
  template slide cloning, text replacement helpers, PNG export, overflow and stale-text checks, and
  a number/equation trace check against the thesis. Use when the user asks for 答辩PPT, 毕业答辩
  幻灯片, 套模板做PPT, 可编辑 pptx, "thesis defense PowerPoint from a template".
metadata:
  stage: slides
---

# defense-pptx：按学校模板生成可编辑答辩 PPTX

## Overview

交付物是可编辑的 `.pptx`（文字是文字，不是截图），视觉以用户给的模板为准。流程：读论文 → 分析模板 → 复制模板原生页作骨架 → 填内容 → 质量检查 → 修复复检。

## When to use

- 学校或实验室给了 PowerPoint 模板，要做毕业答辩、中期、开题或项目汇报的 `.pptx`。
- 已有一份旧 PPT，要按论文更新并套新模板。

## When NOT to use

- 不要求 `.pptx`、希望得到 LaTeX 源码：单篇论文用 `beamer-talk`；中文学位论文 XeLaTeX 工程用 `beamer-talk`。
- 海报：`academic-poster`。
- 单张图的设计、绘制：`presentation-pipeline`（图件设计模式）、`tikz-figures`、`drawio-figures`、`data-plotting`。
- 要从零设计一套新视觉风格：本 skill 默认不重设计模板，需要时先让作者明确同意。

## Core procedure

受管课题先核对工作流 `status` 中有效的 `evidence_scope`。在答辩页区分正式结论、限缩结论、反例和证据缺口，备注保留论断 ID 与来源。受阻或未验证内容不得写成已证明的结果。范围失效时先重新核验。

1. **确认输入。** 论文（PDF/LaTeX/Markdown 目录）、模板 PPTX、可选旧 PPT、输出路径。
2. **抽取论文上下文。** `python scripts/extract_thesis_context.py --input <论文目录或文件> --output context.md`，再直接读摘要、引言、方法、实验、结论。用 `\includegraphics` 与题注建立**图片白名单**：只放论文引用的图，或用户明确认可的图；不要从模板或旧 PPT 里沿用看起来相关的图。
3. **分析模板。** 能用 PowerPoint 时导出模板页 PNG，看封面、目录、导航、章节页、正文卡片、图表页、总结页的样式，记下字体、字号、品牌色、卡片尺寸。
4. **搭原生骨架。** 优先复制并复用模板原生页，而不是在空白页上重建。Windows + PowerPoint：`scripts/clone_template_deck.ps1`（`-SlideSequence "1,2,3,4,4,6"` 可复用某页）。否则用 python-pptx 复制并核对骨架有效。
5. **填内容。** 先 `python scripts/dump_pptx_content.py --pptx 骨架.pptx --output dump.md` 看每个形状的真实文本，再用 `scripts/pptx_template_tools.py` 的 `replace_partial_text`（正文）、`replace_exact_text`（短标签）、`write_table`、`replace_picture`。本科答辩一般 12–16 页；一页一个信息，先缩短文字、拆页，再考虑改字号。
6. **溯源检查（必做）。** `python scripts/check_trace.py --slides final.pptx --source <论文.tex/.md/.pdf>`：幻灯片上出现但论文里找不到的数字，逐个处理（派生值写明来源，否则删除或改为论文里的值）。脚本只报告，不改。
7. **质量检查。**
   - 文字残留：`python scripts/scan_pptx_text.py --pptx final.pptx --bad "项目简介,TODO,占位"`。
   - 溢出：Windows + PowerPoint 用 `scripts/inspect_pptx_overflow.ps1`；没有 PowerPoint 用 `python scripts/estimate_overflow.py --pptx final.pptx`（启发式估计，只提示看哪页）。
   - 视觉：Windows + PowerPoint 用 `scripts/export_pptx_png.ps1` 导出每页 PNG，再 `scripts/make_contact_sheet.py` 生成总览图，人工看总览并放大检查风险页。没有 PowerPoint 时说明“未做渲染检查”，请作者在 PowerPoint 里过一遍。
   - 判据见 `references/pptx_quality_gate.md`（导航状态、目录与页序一致、旧模板词、图比例、表格可读、字体回退）。
8. **修复并复检**，直到干净。最后汇报：输出路径、页数、主要改动、做了哪些检查、哪些需要作者人工确认。

## Output

可编辑 `final.pptx`、`context.md`、溯源检查结果、质量检查记录；覆盖前先备份原文件。

## Dependencies and limits

- Python 3.10+，包见 `requirements.txt`（python-pptx、Pillow、PyMuPDF、pypdf）；缺失时脚本会提示安装。
- `.ps1` 脚本依赖 Windows + Microsoft PowerPoint（COM）；非 Windows 或没有 PowerPoint 时跳过，改用 `estimate_overflow.py` 并如实说明未渲染。若加载项阻止 COM，只临时处理出问题的加载项并告知用户。
- python-pptx 不能完全模拟 PowerPoint 的排版；模板主色可用环境变量 `THESIS_PPTX_BRAND_RED` 设置。
- 示例 `examples/minimal_markdown/run_example.py`：用代码现场生成一个极简模板和 4 页成品，演示整条脚本链。

## Boundaries

- 不凭题目生成：有论文源文件就必须先读。数字、公式、结论只能来自论文或作者的结果。
- 保持模板：不擅自改封面、配色、导航、页眉；字号先通过精简内容保持。
- 论文以外的图要作者明确认可。
- 终稿由作者确认。
