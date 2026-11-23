# 来源与许可证登记

> 范围：**仅自用，不对外发布**（2026-11-20 确认）。本文件只做登记，不做换源、重写或合规判断。
> 若将来要公开或商用，须先逐项复核本表，本表不构成许可证审查结论。
>
> 数据来源：旧合集说明（原 `heji/README.md`，已并入根 `README.md`）、`paper/THIRD_PARTY_NOTICES.md`、各 skill 的 `PROVENANCE.md`。
> 标"待核"的表示这些文档只写了"有 LICENSE"而未写类型，我没有逐个打开核对。

## 已知有使用限制的来源（发布前必看）

| 来源 | 许可证 | 影响到的 skill | 限制 |
|---|---|---|---|
| Supervisor-Skills (HKUSTDial) | CC BY-NC-SA 4.0（部分 skill 声明 CC BY 4.0） | `benchmark-paper-template`、`deep-research`、`drawio-reconstruction`、`figure-designer`、`idea-evaluator`、`intro-drafter`、`paper-polish`、`paper-writer`、`pre-submission-reviewer`、`rebuttal-guidance`、`tech-paper-template`、`vibe-research-workflow`，以及改写自它的 `latex-toolkit`、`paper-pipeline`、`rebuttal-writer`、`reference-verifier`、`stats-audit`、`survey-paper-writer`；`docs/handbook/zh/`、`docs/handbook/en/` | 非商业；衍生需同协议共享 |
| academic-writing-skills (bahayonghang) | PolyForm Noncommercial 1.0.0 | `latex-thesis-zh`、`academic-defense-beamer`、`thesis-literature`（部分） | 仅限非商业 |
| oral-paper-skill (Adkid-Zephyr) | **无 LICENSE** | `exemplar-learning`，以及 `rebuttal-writer`、`reference-verifier`、`review-simulator`、`stats-audit` 中的借鉴部分 | 无授权；旧合集 README 要求"仅作参考，不复用其文本" |
| paper-plot-skills | **无 LICENSE** | `plot-from-image`、`data-plotting`（各含 8 个样式脚本的拷贝，`assets/styles/`） | 无授权；旧合集 README 要求"仅作参考，不复用" |

## 其余来源

| 来源 | 许可证 | 用于 |
|---|---|---|
| drawio-reconstruction (VCG-Bench authors) | MIT | `drawio-reconstruction` |
| Great-AAAI-Writing-Skills (HansonLegacy) | MIT | `venue-compliance`、`review-simulator`、`section-playbook` |
| paperjury (Yiran Wang) | MIT | `venue-compliance`、`review-simulator`、`latex-toolkit` |
| cvpr-paper-playbook | MIT | `venue-compliance`、`rebuttal-writer` |
| paper-writing-skill (Arpit Gupta) | MIT | `review-simulator`、`section-playbook` |
| awesome-rebuttal | MIT | `rebuttal-writer` |
| latex-arxiv-SKILL (appautomaton) | MIT | `latex-toolkit`、`survey-paper-writer`、`reference-verifier` |
| academic-deai | MIT | `revision-gate` |
| academic-revision-checklist (Nanjie Rao) | 文本 CC BY 4.0，脚本 MIT | `revision-gate` |
| nature-skills | 仓库 Apache-2.0，部分技能 MIT，见各技能的声明和附带许可证 | 本轮移植与原有技能的补充功能见 [功能对照](docs/NATURE_INTEGRATION.md)，[上游 Apache-2.0 文本](docs/licenses/nature-skills-Apache-2.0.txt) |
| humanizer-zh-next、ChineseResearchLaTeX | MIT | `rebuttal-writer`（仅原则）；ChineseResearchLaTeX 另用于 `citation-checker`、`literature-review-zh`、`literature-search`、`research-idea` |
| academic-research-skills | MIT（旧 README） | `sr-screener`、`submission-package`、`integrity-audit`、`review-simulator`、`paper-pipeline` |
| vibe-thesis-skills | Apache-2.0（旧 README） | `chapter-structure-refactor`、`formula-normalizer`、`image-description`、`svg-flowchart`、`thesis-polish-zh`、`thesis-reviewer`、`thesis-literature` |
| paper_format_agent | MIT（旧 README） | `paper-format-agent` |
| thesis-creator | 有 LICENSE，类型待核 | `thesis-pipeline` |
| paper-search-pro | Apache-2.0（旧 README） | `literature-search` |
| CiteCheck | MIT（旧 README） | `citation-checker` |
| scipilot-cite-skill | MIT（旧 README） | `citation-checker`、`literature-search` |
| scipilot-figure-skill | 有 LICENSE，类型待核 | `data-plotting` |
| paper-deep-reader-skill | 有 LICENSE，类型待核 | `paper-deep-reader` |
| scholaraio | 有 LICENSE，类型待核 | `citation-checker`、`literature-review-zh`、`literature-search`、`paper-deep-reader`、`academic-poster` |
| RigorPilot-Skills | 有 LICENSE；`实验组合推荐.md` 记为 MIT | `paper-reproduction`、`repo-analyze`、`research-explore`、`safe-debug`、`train-run` |
| build-research-evidence | Apache-2.0 | `experiment-plan`、`experiment-run`、`result-audit`、`result-to-claim`、`venue-evidence-audit` |
| Auto-claude-code-research-in-sleep (ARIS) | MIT | `experiment-plan`、`experiment-queue`、`experiment-run`、`result-audit`、`result-to-claim` |
| science-superpowers | MIT | `investigating-anomalous-results`、`setting-up-reproducible-analysis`、`verifying-results-before-claiming` |
| labrat | MIT | `experiment-plan`、`paper-reproduction` |
| thesis-defense-pptx-skill | Apache-2.0（旧 README） | `defense-pptx` |
| beamer-academic | 有 LICENSE，类型待核 | `beamer-talk` |
| opentikz | 有 LICENSE，类型待核 | `tikz-figures` |
| academic-figure-skills | 有 LICENSE，类型待核 | `ai-figure-pipeline`、`data-plotting` |
| thesis-figure-skill | 有 LICENSE，类型待核 | `drawio-figures`、`tikz-figures` |

## 维护规则

- 新增或改写来自外部的内容，同步在对应 skill 的 `PROVENANCE.md` 和本表登记。
- Supervisor-Skills 的上游副本放在仓库外的 `../<仓库目录名>-extras/Supervisor-Skills/`（自带 `.git`，不入本仓库），同步策略见后续的 `docs/UPSTREAM.md`。

> 注（2026-11-23）：本文里出现的部分 skill 名已在精简中并入其他 skill 或删除，旧名到新位置的对照见 `docs/SLIMMING.md`。这里的旧名按"来源登记"保留。
