# thesis 包：T 中文学位论文链

中文硕博学位论文的一整套 skill，面向 Claude Code 和 Codex。论文怎么推进见 `thesis-pipeline`。
英文期刊/会议论文的 skill 在姊妹项目 `paper`，本项目按名称路由过去，名单见 `external_skills.txt`。

## Skills

## 0. Workflow and routing

| Skill | What it does |
|---|---|
| [`thesis-pipeline`](skills/thesis-pipeline/SKILL.md) | Routes a Chinese master's or doctoral thesis project through its lifecycle, from literature and chapter structure to format, build, review... |

## 2. Literature

| Skill | What it does |
|---|---|
| [`thesis-literature`](skills/thesis-literature/SKILL.md) | Literature workflow for a Chinese thesis: search a local . |

## 3. Writing and polish

| Skill | What it does |
|---|---|
| [`chapter-structure-refactor`](skills/chapter-structure-refactor/SKILL.md) | 整章/连贯多节的结构重构：分析章节意图与逻辑主线，重排素材、重写论证链条，输出学术级整章改写。 |
| [`thesis-polish-zh`](skills/thesis-polish-zh/SKILL.md) | 中文学位论文段落级润色与人味化：学术润色、术语统一、公式规范、逻辑优化，以及降低模板化/AI 腔、改写得更自然， 输出到草稿目录并附修改说明。 |

## 4. Figures and formulas

| Skill | What it does |
|---|---|
| [`thesis-polish-zh`](skills/thesis-polish-zh/SKILL.md) | Normalizes math formulas in Markdown or LaTeX thesis text (display and inline style, numbering text, LaTeX syntax fixes), checks symbol... |
| [`thesis-polish-zh`](skills/thesis-polish-zh/SKILL.md) | Writes the in-text academic description of thesis or paper figures (maps, flowcharts, data charts, concept diagrams) under the principle... |
| [`drawio-figures`](skills/drawio-figures/SKILL.md) | Generates clean, publication-style flowcharts as SVG (optionally exported to PDF for XeLaTeX) from a node list, natural-language steps, or... |

## 5. Format and build

| Skill | What it does |
|---|---|
| [`latex-thesis-zh`](skills/latex-thesis-zh/SKILL.md) | Chinese LaTeX thesis assistant for existing . |
| [`paper-format-agent`](skills/paper-format-agent/SKILL.md) | Inspect, score and repair the formatting of Word (. |

## 6. Review and audit

| Skill | What it does |
|---|---|
| [`thesis-reviewer`](skills/thesis-reviewer/SKILL.md) | 学位论文评审与语义审查：以导师/盲审专家视角做宏观评审（选题综述、方法、工作量、逻辑结构、写作规范）， 再做语义精审（重复、冗余、术语冲突、跨章衔接），并默认附 AI 痕迹风格审查（Part C）。 |

## 8. Defense

| Skill | What it does |
|---|---|
| [`beamer-talk`](skills/beamer-talk/SKILL.md) | Chinese thesis defense deck builder for an existing XeLaTeX master's/PhD thesis repository. |

## 目录

```
skills/<name>/   SKILL.md, PROVENANCE.md, agents/openai.yaml, references/, scripts/, tests/
scripts/         lint_skills.py, lint_project.py, check_shared_sync.py, build_meta.py, add_toc.py
AUTHORING.md     规范
external_skills.txt  可路由到的论文项目 skill 名单
```

## 维护

```
pip install -r requirements-lint.txt
python scripts/build_meta.py && python scripts/lint_skills.py && python scripts/lint_project.py && python scripts/check_shared_sync.py
```

## 需要知道的限制

- 本机没装 TeX 和 Typst：`latex-thesis-zh` 的编译、`beamer-talk` 的 Beamer/Touying 编译与 PDF 检查没有真实跑过，只测了其余检查和提示路径。
- `drawio-figures` 的 SVG 转 PDF 需要 `cairosvg` 或 Inkscape，未实际导出过。
- `thesis-literature` 的两个 Zotero 脚本没连过真实 Zotero，只测了不可达时的报错和解析逻辑。
- `paper-format-agent` 依赖 `python-docx`、`lxml`；它的 JSON 预设不能从命令行直接加载。
- 去 AI 味和检测类脚本是自查工具，指出需要重写的段落，不是要优化的分数。
- 用不到的 skill 已移出本仓库（原先放在仓库外的 `buyong` 目录）。
