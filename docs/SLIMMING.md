# SLIMMING：skill 精简记录（2026-11-23）

67 个 skill 精简为 49 个。动机：skill 太多，描述文本常驻上下文，且若干 skill 功能重合或很少用到。做法是**并入**而不是丢内容：被并入 skill 的 `SKILL.md` 变成目标 skill 的 `references/<旧名>.md`，脚本、资源、测试、`PROVENANCE.md` 一并搬入；目标 skill 的 `SKILL.md` 增加模式入口。回退用 `git revert`，或看分支 `refactor/slim-skills` 之前的提交。

## 并入

| 旧 skill | 并入 | 入口 |
|---|---|---|
| `drawio-reconstruction` | `drawio-figures` | `references/drawio-reconstruction.md` |
| `svg-flowchart` | `drawio-figures` | `references/svg-flowchart.md` |
| `plot-from-image` | `data-plotting` | `references/plot-from-image.md` |
| `reference-verifier` | `citation-checker` | `references/reference-verifier.md` |
| `rebuttal-guidance` | `rebuttal-writer` | `references/rebuttal-guidance.md` |
| `formula-normalizer` | `thesis-polish-zh` | `references/formula-normalizer.md` |
| `image-description` | `thesis-polish-zh` | `references/image-description.md` |
| `benchmark-paper-template` | `tech-paper-template` | `references/benchmark-paper-template.md` |
| `train-run` | `experiment-run` | `references/train-run.md` |
| `revision-gate` | `paper-polish` | `references/revision-gate.md` |
| `intro-drafter` | `paper-writer` | `references/intro-drafter.md` |
| `section-playbook` | `paper-writer` | `references/section-playbook.md` |
| `verifying-results-before-claiming` | `result-audit` | `references/verifying-results-before-claiming.md` |
| `idea-evaluator` | `research-idea` | `references/idea-evaluator.md` |
| `academic-defense-beamer` | `beamer-talk` | `references/academic-defense-beamer.md` |
| `repo-analyze` | `paper-reproduction` | `references/repo-analyze.md` |

## 删除

- `vibe-research-workflow`：工具推荐式的元建议，不是任务 skill，没有其他 skill 引用。
- `exemplar-learning`：与 `section-playbook`、`tech-paper-template` 重叠，且借鉴来源无授权（见 `SELFUSE.md`）。内容仍在 git 历史里。

## 注意

- `academic-defense-beamer` 原属 T 链（`thesis`），并入后在 F 层（`presentation`）的 `beamer-talk` 里；T 链仍通过 `external_skills.txt` 按名称路由到 `beamer-talk`。它原来的 `references/content-rules.md` 在目标里改名为 `references/defense-content-rules.md`。
- 合并后的 `references/<旧名>.md` 顶部有一段说明，含原来的触发描述；那些文件里提到"本 skill"的地方指的是原 skill 的流程，`scripts/`、`references/`、`assets/` 相对目标 skill 根目录。
- `LICENSES.md`、`UPSTREAM.md`、`SELFUSE.md`、各 `PROVENANCE.md` 里的旧名字是来源登记，保留原样，按本表对照。
- 12 个 Supervisor-Skills 上游 skill 中，`benchmark-paper-template`、`drawio-reconstruction`、`idea-evaluator`、`intro-drafter`、`rebuttal-guidance`、`vibe-research-workflow` 在本地已不是独立目录；`scripts/upstream_diff.py` 会报 "not present locally" 或 "local only"，同步上游时按本表找到对应的 `references/` 文件手工合并。
- 自带测试：`latex-thesis-zh`（1118 通过、7 跳过）、`citation-checker`（62）、`experiment-run`（13，含训练模式）、`beamer-talk`（253 通过、6 跳过，含原 `academic-defense-beamer` 的测试）等与精简前一致；`beamer-talk` 的入口测试改为读 `references/academic-defense-beamer.md`，`latex-thesis-zh` 的一个测试改指向新位置。

## 从 66 个入口精简到 49 个

本轮移出了 `experiment-log`、`image-to-pptx`、`journal-citation-search`、`literature-digest`、`literature-discovery`、`social-science-research`。

11 项能力继续随所属技能安装。模式目录保留原有工作流、来源、脚本、资产与测试。

| 原入口 | 现在的入口 | 工作流 |
| --- | --- | --- |
| `paper-card` | `paper-deep-reader` | [模式入口](../research/skills/paper-deep-reader/references/paper-card/workflow.md) |
| `reference-metadata-audit` | `citation-checker` | [模式入口](../research/skills/citation-checker/references/reference-metadata-audit/workflow.md) |
| `data-availability` | `submission-package` | [模式入口](../paper/skills/submission-package/references/data-availability/workflow.md) |
| `journal-figures` | `data-plotting` | [模式入口](../presentation/skills/data-plotting/references/journal-figures/workflow.md) |
| `deep-research` | `literature-review-zh` | [模式入口](../research/skills/literature-review-zh/references/deep-research/workflow.md) |
| `figure-designer` | `presentation-pipeline` | [模式入口](../presentation/skills/presentation-pipeline/references/figure-designer/workflow.md) |
| `pre-submission-reviewer` | `review-simulator` | [模式入口](../paper/skills/review-simulator/references/pre-submission-reviewer/workflow.md) |
| `chapter-structure-refactor` | `thesis-polish-zh` | [模式入口](../thesis/skills/thesis-polish-zh/references/chapter-structure-refactor/workflow.md) |
| `setting-up-reproducible-analysis` | `experiment-run` | [模式入口](../research/skills/experiment-run/references/setting-up-reproducible-analysis/workflow.md) |
| `investigating-anomalous-results` | `safe-debug` | [模式入口](../research/skills/safe-debug/references/investigating-anomalous-results/workflow.md) |
| `venue-evidence-audit` | `experiment-plan` | [模式入口](../research/skills/experiment-plan/references/venue-evidence-audit/workflow.md) |

DeepXiv 在现有检索与综述技能下提供按需模式。官方 SDK 用于补充搜索和分节阅读，增强版通过已有证据缓存接入。正式引用回到原文或出版来源核验。
