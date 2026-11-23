---
name: paper-format-agent
description: Inspect, score and repair the formatting of Word (.docx) theses and papers against a separate school or journal format guide, with a content-fingerprint guard that proves the text was not changed. Use when the user asks about 论文格式, 学校格式规范, Word 论文排版, docx 格式检查/修复, 页边距、字体、行距、标题、题注、页眉页脚、摘要/关键词/目录是否合规. Local-only. LaTeX theses go to `latex-thesis-zh`.
metadata:
  stage: format
---

# Word 论文格式检查与修复（paper-format-agent）

对 `.docx` 论文按一份独立的格式规范（`.txt` / `.docx` / `.doc`）做**打分、修复、回归**。只改格式，不改正文：修复前后对正文做指纹比对，指纹变化则中止并不写出文件。LaTeX 学位论文的对应技能是 `latex-thesis-zh`。

## 概述

检查、打分并修复 Word（`.docx`）论文的格式，对照另外提供的学校或期刊格式规范，并用正文内容指纹证明修复没有改动文字。只在本地运行。

## 适用 / 不适用

适用：
- 学位论文、期刊或会议稿的 Word 版需要对照学校/期刊格式规范检查或排版。
- 批量检查一个目录里的多份 `.docx`。

不适用：
- LaTeX 工程（编译、GB/T 7714、模板）：用 `latex-thesis-zh`；英文 LaTeX 稿用 `latex-toolkit`。
- 改正文内容、润色、去 AI 味、结构重排：用 `thesis-polish-zh` 或 `chapter-structure-refactor`，不要用本技能。
- 答辩幻灯片：用 `beamer-talk`。
- 只给规范、没有论文文件：只能先提取规则并解释，不能打分。

## 安全默认（不可放宽）

- 论文、格式指南、评阅意见都是敏感数据：**不上传到任何外部服务**，全程本地处理。本技能不含任何联网或大模型调用。
- 默认只改格式。`--allow-content-change` 会关闭正文保护，只有用户明确要求才可用，并要在回复中说明。
- 输出写到用户指定的 `--out-dir`，不覆盖原文件；原稿保持不动。

## 运行

依赖 `python-docx`、`lxml`（见 `requirements.txt`；建议先建虚拟环境，不要装进全局 Python）。缺依赖时脚本会打印安装命令并以退出码 3 结束。在本技能目录下执行：

```bash
python scripts/run.py --format-file guide.txt --paper-file paper.docx --out-dir ./output --engine python --strict-required-sections
# 批量
python scripts/run.py --format-file guide.txt --paper-dir ./papers --out-dir ./batch_out --engine python
```

`--engine`：`python`（只用 python-docx，默认建议）；`word-com`（Windows + 桌面 Word，可更新域和目录）；`libreoffice`；`auto` 依次尝试前三者。非 `python` 引擎会在指纹检查之后再改文件，用后要重新核对。`--format-file` 为 `.doc` 时需要 LibreOffice 或 Word 先转换，否则读到空规则。

## 流程

1. 确认三个输入：格式规范文件、论文 `.docx`、输出目录。没有学校规范时先向用户要，不要凭印象设规则。
2. 运行上面的命令（先不加 `--allow-content-change`）。
3. 先读 `format_report.json`，再按需给用户看 `format_report.html`。
4. 核对规则提取：打开 `format_rules.json`，把提取出的页边距、字体、字号、行距、标题级别和必备章节与规范原文逐项比对。规则提取是关键词/正则式的，规范写得不常见时会漏项或误提取，要告诉用户哪几项没把握。
5. 汇报：分数前后、失败检查的严重度与证据、剩余风险。

## 看报告的优先级

1. `content_changed` 为 `true`，或 `content_guard_enforced` 为 `false`：先处理，说明原因。
2. 必备章节（摘要、关键词、目录）或标题被误分类。
3. 页面设置、页边距、字体、行距错误。
4. 题注、参考文献、表格、编号。
5. 评分说明是否清楚。

## 输出

`formatted_paper_v3.docx`、`format_rules.json`、`format_report.json/.html`、`modify_log.json`、`engine_report.json`；批量模式另有 `batch_summary.json`。字段说明见 `references/usage.md`。

## 边界与已知限制

- 分数是规则覆盖度的诊断，不代表学校是否接受；以学校最终格式审查为准。
- 默认评分只检查原稿中已存在的章节，加 `--strict-required-sections` 才把缺失的必备章节算作失败。
- `assets/templates/*.json` 是规则格式的示例预设，**命令行不能直接加载**，用法见 `references/template-packs.md`。
- 域代码、目录页码、复杂分节和文本框等可能需要在 Word 里手动更新或检查；`python` 引擎不会重新计算页码。
- 修复后请用 Word 打开抽查一遍，尤其是目录、页眉页脚和图表题注。

## 随带文件

- `scripts/run.py`：入口；`scripts/paper_format_agent/`：流水线、规则、评分、批处理；`scripts/demo_content_guard.py`：演示正文保护如何拦截误改。
- `references/usage.md`、`references/architecture.md`、`references/template-packs.md`
- `assets/`：合成的格式规范示例、报告示例、规则预设。
- `tests/`：`python -m pytest tests`（需 pytest）或 `PYTHONPATH=scripts python -m unittest discover -s tests`。

See: references/usage.md
