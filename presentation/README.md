# presentation 包：F 图与汇报层

论文配图与汇报：数据图、TikZ/Draw.io 示意图、AI 绘制的示意图、Beamer 汇报、PPTX 答辩稿、海报。面向 Claude Code 和 Codex。不知道用哪个时从 `presentation-pipeline` 进入。
姊妹项目：`paper`、`thesis`（含中文论文 Beamer 答辩 `beamer-talk`）、`research`；名单见 `external_skills.txt`。

## Skills

## 0. Workflow and routing

| Skill | What it does |
|---|---|
| [`presentation-pipeline`](skills/presentation-pipeline/SKILL.md) | Routes figure, slide and poster work for a paper, thesis or talk to the one skill that fits, covering data plots, TikZ and Draw. |

## 1. Data plots

| Skill | What it does |
|---|---|
| [`data-plotting`](skills/data-plotting/SKILL.md) | Data-visualization consultant for papers, theses and talks: profiles the data first, picks the chart for the claim, blocks classic errors... |
| [`data-plotting`](skills/data-plotting/SKILL.md) | Rebuilds a plot from an image as editable matplotlib code: measures aspect ratio, detects fonts, spines, ticks, colors and special... |

## 2. Diagrams and schematic figures

| Skill | What it does |
|---|---|
| [`ai-figure-pipeline`](skills/ai-figure-pipeline/SKILL.md) | Plans, draws and audits AI-generated academic schematic figures (architecture, framework, pipeline, overview figure) in three stages... |
| [`drawio-figures`](skills/drawio-figures/SKILL.md) | Generates editable Draw. |
| [`tikz-figures`](skills/tikz-figures/SKILL.md) | Writes, edits and verifies TikZ/LaTeX figures for papers, theses and slides: reuses a bundled library of icons, editable templates and... |

## 3. Slides

| Skill | What it does |
|---|---|
| [`beamer-talk`](skills/beamer-talk/SKILL.md) | Builds academic Beamer slides (XeLaTeX) from a thesis or paper given as . |
| [`defense-pptx`](skills/defense-pptx/SKILL.md) | Builds, polishes and quality-checks editable PowerPoint (. |

## 4. Posters

| Skill | What it does |
|---|---|
| [`academic-poster`](skills/academic-poster/SKILL.md) | Plans and builds an academic poster: one-sentence claim, section plan, text budget check, figure-first layout, and an editable PPTX poster... |

## 目录

```
skills/<name>/   SKILL.md, PROVENANCE.md, agents/openai.yaml, references/, scripts/, tests/
scripts/         lint_skills.py, lint_project.py, check_shared_sync.py, build_meta.py, add_toc.py
AUTHORING.md     规范（含图表与汇报的保真规则）
```

## 维护

```
pip install -r requirements-lint.txt
python scripts/build_meta.py && python scripts/lint_skills.py && python scripts/lint_project.py && python scripts/check_shared_sync.py
```

## 需要知道的限制

- **没有 TeX**：`beamer-talk` 的主题与布局、`tikz-figures` 的编译与字符缺失检查、海报的 tikzposter 骨架都没编译过；TikZ 的静态检查和库检索测过。
- **没有图像生成服务**：`ai-figure-pipeline` 的绘制阶段没测；分析、抠图切片、PPTX 组装和 PDF 抽图用合成样例测过。
- `defense-pptx` 的 COM 质检在本机（装有 PowerPoint）真实跑过；换机器时可用 `estimate_overflow.py`，它只是估算，只在合成幻灯片上测过。真实学校 PPTX 模板、PDF 论文输入、A0 海报没测。
- `academic-poster` 的来源很薄（原文只有约 90 行提纲），大部分内容是原创；字数预算和最小字号是经验值，不是会议规定。
- `data-plotting` 的中文字体、plotly 导出、SciencePlots、LaTeX 模式没测；样式脚本里的数字只是版式演示。
- `ai-figure-pipeline` 没带去除 AI 图片 C2PA/XMP 标记的脚本，并在 SKILL.md 说明不应去除；如需要可从原项目取回。
- 凡把内容发送到外部服务（图像生成、上传），都需作者明确同意。
- 用不到的项目：暂无（本组全部并入）。
