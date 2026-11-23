---
name: beamer-talk
description: >-
  Builds academic Beamer slides (XeLaTeX) from a thesis or paper given as .tex, .docx or .pdf:
  material extraction, a three-round outline confirmation, 16 layout skeletons, a built-in
  academic theme with five colour schemes, compile and layout debugging, and speaker notes. Use
  when the user asks for Beamer 答辩稿, 开题PPT, 学术报告, 会议报告幻灯片, 论文幻灯片, "make Beamer
  slides from a paper or thesis". Also has a thesis-repository mode for an existing Chinese
  XeLaTeX thesis repo: read-only extraction, page planning, speaker notes and a fidelity gate.
metadata:
  stage: slides
---

# beamer-talk：从论文生成学术 Beamer 幻灯片

## Overview

流水线：论文 → 素材提取 → 大纲（对话中三轮确认）→ 内容填充 → 编译与版面检查 → 交互修改 → 讲稿（可选）。
输入可以是 `.tex`（最好，图和公式可直接复用）、`.docx`、`.pdf`（图会有质量损失）。
输出是 `defense.tex` + `beamerthemeAcademic.sty` + `materials/figures/`，有 XeLaTeX 时再编译出 PDF。

本 skill 有两种模式。**单文件模式**（本文主流程）：源材料是一篇论文或学位论文文件（`.tex`、`.docx`、`.pdf`）。**学位论文仓库模式**（`references/academic-defense-beamer.md`）：源材料是完整的中文 XeLaTeX 学位论文工程（多章 `.tex`、学校模板），只读抽取章节、图、公式，按汇报时长规划页数，生成答辩 Beamer 或 Typst Touying 讲稿，并跑忠实度检查（数字、图、公式是否来自论文）和页面预览。该文件的 `references/content-rules.md` 在本 skill 里改名为 `references/defense-content-rules.md`。

## When to use

- 答辩、开题、会议报告需要 Beamer 幻灯片，源材料是一篇论文或学位论文文件。
- 用户要把一篇论文做成 15–50 页的报告，并希望有可编辑的 LaTeX 源码。
- 中文学位论文是完整的 XeLaTeX 工程，要答辩 Beamer、预答辩、答辩讲稿、提问准备、按时长规划页数：走学位论文仓库模式，读 `references/academic-defense-beamer.md`。

## When NOT to use

- 必须交付 `.pptx`，或学校给了 PowerPoint 模板：用 `defense-pptx`。
- 要做海报：用 `academic-poster`。
- 要设计或重绘单张图：用 `presentation-pipeline`（图件设计模式）、`tikz-figures`、`drawio-figures`。
- 要改论文正文或排版：用 `latex-toolkit`（英文）或 `latex-thesis-zh`（中文学位论文）。

## Core procedure

1. **素材与配置。** 定位论文文件，确认有无学校 Beamer 模板，生成或读取 `config.yaml`（单位、作者、报告类型、配色、时长、语言）。论文语言与 PPT 语言不同时先建术语表。
   See: references/materials-and-language.md
2. **提取素材。** `python scripts/extract_figures.py <论文文件>` 把图放进 `materials/figures/`（tex 解析 `\includegraphics` 与 `\graphicspath`，docx 取内嵌图，pdf 取内嵌图）。向用户展示图目录，问哪些图必须出现。公式、表格、章节结构一并提取到 `materials/`。
3. **大纲。** 在对话中分三轮确认：整体结构 → 逐章页面与版式 → 最终汇总。**用户明确确认最终汇总之前不进入生成。** 通过后保存 `outline.md`。
   See: references/outline-dialogue.md
4. **生成。** 复制 `assets/beamerthemeAcademic.sty`，按 `references/tex-header.md` 写导言区（字体按操作系统选行），逐页按 `references/layouts.md` 的版式骨架填内容。写作规则：不滥用 itemize，相邻页组合方式不同，标题具体像答辩学生写的，每页文字量受限，图表连续编号。
   See: references/content-rules.md
   See: references/writing-style.md
5. **溯源检查（必做）。** 幻灯片上的每个数字和公式必须来自论文：
   `python scripts/check_trace.py --slides defense.tex --source <论文.tex 或 .md/.pdf> --check-figures`
   逐条处理：派生值或取整要在备注里说明来源，找不到出处的数字删除或改为论文里的值。脚本只报告，不替作者改。
6. **编译与版面排错。** `bash scripts/compile.sh defense.tex`（需 XeLaTeX；没有则交付 `.tex` + `.sty` + 图，建议 Overleaf）。读 `.log` 处理 Overfull、图文重叠、图缺失，最多重试三次。
   See: references/compile-edit-notes.md
7. **交互修改。** 用户说“这页不好看”这类模糊意见时，给 2–3 个具体选项让用户选，而不是让用户描述。
8. **讲稿与配速（可选）。** 每页要点、建议时长、总时长表；需要时用 `\note{}` 嵌入。

## Output

`defense.tex`、`beamerthemeAcademic.sty`、`materials/`、`outline.md`、（若能编译）`defense.pdf`，以及一份溯源检查结果。
页数参考：答辩 35–50，开题 25–35，会议 15–25。

## Dependencies and limits

- 编译需要 XeLaTeX 和中文字体；没有安装时只交付源码。脚本只依赖标准库；`extract_figures.py` 处理 docx 需要 `python-docx`（缺失时退回解压），处理 pdf 需要 `pdfimages` 或 `PyMuPDF`，缺失会给出安装提示。见 `requirements.txt`。
- 版面质量以编译后的 PDF 为准；本 skill 的版式骨架和主题文件在整理时没有真实编译验证（见 PROVENANCE.md）。

## Boundaries

- 数字、公式、结论只能来自论文或作者的结果；不为凑页数编造内容。
- PDF 取图不得用整页截图；图里带有论文正文说明取错了。
- 不重绘他人论文的图冒充自己的；需要重绘时只重绘作者自己的图。
- 学校模板和规范优先于内置主题。
- 最终稿由作者确认。
