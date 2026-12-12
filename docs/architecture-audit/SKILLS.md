# 49 个技能的审查清单

基线 `695e076`。点击名称可核对入口。长度为解析后描述和正文的 Unicode 字符数。正文提及包括协作、反向跳转和排除条件，不表示一定调用。引用列统计 references 下的 Markdown 文件数。测试列只看技能根目录下是否有 tests。所有处置均为建议。

## router

| 技能 | 描述 / 正文 | 引用 | 测试 | 正文提及的其他技能 | 建议与依据 |
|---|---:|---:|:---:|---|---|
| [research-router](../../router/skills/research-router/SKILL.md) | 198 / 2452 | 0 | — | experiment-pipeline、integrity-audit、paper-pipeline、presentation-pipeline、result-to-claim、thesis-pipeline | **弱化入口** 分流不明确的跨链请求；区分草拟方案与正式实验卡，明确任务直达。 |

## research

| 技能 | 描述 / 正文 | 引用 | 测试 | 正文提及的其他技能 | 建议与依据 |
|---|---:|---:|:---:|---|---|
| [experiment-pipeline](../../research/skills/experiment-pipeline/SKILL.md) | 177 / 2675 | 5 | 有 | experiment-plan、experiment-queue、experiment-run、literature-download、paper-pipeline、paper-reproduction、paper-to-pptx、research-explore、research-idea、research-router、result-audit、result-to-claim、safe-debug、stats-audit、thesis-pipeline | **重构** 受管状态与审批；先消除暂停隐式恢复，咨询路径独立。 |
| [research-idea](../../research/skills/research-idea/SKILL.md) | 625 / 3024 | 20 | 有 | experiment-pipeline、experiment-plan、literature-review-zh、literature-search、paper-deep-reader | **精简** 提出可证伪问题；保留查新锚点，按争议触发追加评审。 |
| [literature-search](../../research/skills/literature-search/SKILL.md) | 429 / 8515 | 52 | 有 | citation-checker、integrity-audit、literature-download、literature-review-zh、paper-deep-reader、research-idea、sr-screener、thesis-literature | **精简** 检索与去重；只把饱和度启发式用于深查，区分零结果和失败。 |
| [literature-download](../../research/skills/literature-download/SKILL.md) | 194 / 24303 | 2 | 有 | literature-search、paper-deep-reader | **保留** 全文下载与机构访问；将异常及特定平台操作按需加载。 |
| [paper-deep-reader](../../research/skills/paper-deep-reader/SKILL.md) | 586 / 6495 | 24 | 有 | bilingual-paper-reader、citation-checker、literature-review-zh、literature-search、paper-pdf-translation、paper-reproduction、research-idea、review-simulator | **保留** 证据卡和精读；只在归档时加载完整卡片模板。 |
| [bilingual-paper-reader](../../research/skills/bilingual-paper-reader/SKILL.md) | 189 / 3983 | 5 | — | paper-deep-reader、paper-pdf-translation | **精简** 双语对照阅读；片段请求避免全篇工作流。 |
| [paper-pdf-translation](../../research/skills/paper-pdf-translation/SKILL.md) | 216 / 4912 | 1 | 有 | bilingual-paper-reader | **保留** PDF译制及版面检查；与对照阅读共享术语规则，不合并交付物。 |
| [literature-review-zh](../../research/skills/literature-review-zh/SKILL.md) | 635 / 3345 | 17 | 有 | citation-checker、latex-thesis-zh、latex-toolkit、literature-search、paper-deep-reader、paper-polish、paper-to-pptx、research-idea、sr-screener、survey-paper-writer、thesis-literature、thesis-polish-zh | **精简** 综述和深查；复用检索池，明确英文深查模式触发。 |
| [citation-checker](../../research/skills/citation-checker/SKILL.md) | 515 / 3714 | 13 | 有 | integrity-audit、literature-review-zh、literature-search、paper-polish、thesis-literature | **重构** 文献真实性和支撑性；区分启发式、外部模型和原文证据。 |
| [paper-reproduction](../../research/skills/paper-reproduction/SKILL.md) | 566 / 6800 | 30 | 有 | experiment-pipeline、experiment-plan、experiment-run、paper-deep-reader、research-explore、result-audit、safe-debug | **保留** 复现既有结果；复用执行与回执，保留原始命令和基线身份。 |
| [research-explore](../../research/skills/research-explore/SKILL.md) | 319 / 6350 | 15 | 有 | experiment-pipeline、experiment-plan、experiment-queue、experiment-run、literature-search、paper-reproduction、research-idea、result-audit、result-to-claim、safe-debug | **重构** 生成并比较探索变体；复用执行器，明确规划可能创建工作树。 |
| [experiment-plan](../../research/skills/experiment-plan/SKILL.md) | 596 / 7608 | 9 | 有 | experiment-pipeline、experiment-queue、experiment-run、paper-reproduction、research-idea、result-audit、result-to-claim、stats-audit | **保留** 冻结实验卡和停止条件；草案允许缺项，执行前严格校验。 |
| [experiment-run](../../research/skills/experiment-run/SKILL.md) | 622 / 6159 | 11 | 有 | experiment-pipeline、experiment-plan、experiment-queue、paper-reproduction、research-explore、result-audit、result-to-claim、safe-debug | **重构** 隔离运行并生成清单；增加配对明细的登记和环境最小化。 |
| [experiment-queue](../../research/skills/experiment-queue/SKILL.md) | 440 / 5900 | 4 | 有 | experiment-pipeline、experiment-plan、experiment-run、result-audit、result-to-claim、safe-debug | **保留** 持久队列；标明旧模式与严格模式的不同成功条件。 |
| [safe-debug](../../research/skills/safe-debug/SKILL.md) | 342 / 2396 | 5 | 有 | experiment-pipeline、latex-toolkit、paper-reproduction、research-explore | **精简** 故障与异常诊断；优先按重复故障和剩余成本停止。 |
| [result-audit](../../research/skills/result-audit/SKILL.md) | 692 / 6496 | 6 | 有 | experiment-plan、experiment-run、result-to-claim、safe-debug、stats-audit | **重构** 原始输出复算；同一运行内的双臂数据需可验。 |
| [result-to-claim](../../research/skills/result-to-claim/SKILL.md) | 514 / 6929 | 2 | 有 | experiment-pipeline、experiment-plan、integrity-audit、paper-writer、result-audit、safe-debug、stats-audit | **合并判定** 论断账本；统一静态证据上限，保留独立校验入口。 |

## paper

| 技能 | 描述 / 正文 | 引用 | 测试 | 正文提及的其他技能 | 建议与依据 |
|---|---:|---:|:---:|---|---|
| [paper-pipeline](../../paper/skills/paper-pipeline/SKILL.md) | 391 / 7197 | 3 | 有 | citation-checker、drawio-figures、experiment-pipeline、integrity-audit、latex-toolkit、literature-review-zh、paper-polish、paper-writer、presentation-pipeline、rebuttal-writer、research-idea、research-router、review-simulator、stats-audit、submission-package、survey-paper-writer、tech-paper-template、venue-compliance | **弱化入口** 论文阶段分流；沿用受管可写范围，已有决定不再确认。 |
| [tech-paper-template](../../paper/skills/tech-paper-template/SKILL.md) | 559 / 7442 | 13 | — | paper-writer、research-idea、review-simulator | **保留** 论证结构与合同；按研究类型加载模板。 |
| [paper-writer](../../paper/skills/paper-writer/SKILL.md) | 506 / 14133 | 26 | — | paper-polish、research-idea、review-simulator、tech-paper-template | **精简** 生成英文稿；按缺证触发检索，试验取消对已核材料的固定检索轮次。 |
| [paper-polish](../../paper/skills/paper-polish/SKILL.md) | 433 / 13122 | 11 | — | paper-writer、research-idea、review-simulator、tech-paper-template | **保留** 润色与原意差异；仅语义变动触发深审。 |
| [survey-paper-writer](../../paper/skills/survey-paper-writer/SKILL.md) | 421 / 6724 | 6 | 有 | citation-checker、latex-toolkit、literature-review-zh、paper-polish、paper-writer、tech-paper-template | **保留** 英文综述成文；复用检索与来源，不混同系统筛选。 |
| [stats-audit](../../paper/skills/stats-audit/SKILL.md) | 510 / 4872 | 6 | — | paper-polish、presentation-pipeline、review-simulator、tech-paper-template | **保留** 统计表达与不确定性；共享独立单位和检验记录。 |
| [integrity-audit](../../paper/skills/integrity-audit/SKILL.md) | 477 / 5570 | 5 | 有 | citation-checker、paper-polish、result-to-claim、review-simulator、stats-audit、venue-compliance | **重构** 逐句回查；校验完整指标键，显式列出漏抽范围。 |
| [review-simulator](../../paper/skills/review-simulator/SKILL.md) | 559 / 8842 | 16 | — | citation-checker、paper-polish、paper-writer、rebuttal-writer、research-idea、stats-audit、venue-compliance | **精简** 模拟意见；按具体风险分配审查视角，评分保持诊断用途。 |
| [rebuttal-writer](../../paper/skills/rebuttal-writer/SKILL.md) | 515 / 8258 | 14 | 有 | paper-polish、paper-writer、result-to-claim、review-simulator、venue-compliance | **合并判定** 复用论断上限，新增证据回流审计；保留回复格式。 |
| [venue-compliance](../../paper/skills/venue-compliance/SKILL.md) | 533 / 5877 | 5 | — | citation-checker、latex-toolkit、paper-polish、paper-writer、rebuttal-writer、review-simulator | **保留** 核对当届要求；保留日期和官方来源。 |
| [submission-package](../../paper/skills/submission-package/SKILL.md) | 511 / 4528 | 19 | 有 | citation-checker、paper-writer、rebuttal-writer、stats-audit、venue-compliance | **保留** 本地材料打包；分离数据可用性核验与实际发布。 |
| [latex-toolkit](../../paper/skills/latex-toolkit/SKILL.md) | 430 / 5439 | 6 | 有 | citation-checker、paper-polish、paper-writer、review-simulator、survey-paper-writer、venue-compliance | **保留** 通用排版工具；让学校和会议模板优先。 |
| [sr-screener](../../paper/skills/sr-screener/SKILL.md) | 474 / 10194 | 5 | — | citation-checker、literature-review-zh、paper-writer、survey-paper-writer | **保留** 系统综述纳排；保留逐条依据与分歧。 |
| [paper-to-patent](../../paper/skills/paper-to-patent/SKILL.md) | 336 / 4743 | 17 | 有 | paper-writer、submission-package | **按需分发** 专门交付格式；不常驻普通论文路径。 |

## thesis

| 技能 | 描述 / 正文 | 引用 | 测试 | 正文提及的其他技能 | 建议与依据 |
|---|---:|---:|:---:|---|---|
| [thesis-pipeline](../../thesis/skills/thesis-pipeline/SKILL.md) | 360 / 3295 | 1 | — | academic-poster、beamer-talk、citation-checker、defense-pptx、drawio-figures、experiment-pipeline、integrity-audit、latex-thesis-zh、literature-review-zh、literature-search、manuscript-to-word、paper-format-agent、paper-pipeline、paper-polish、presentation-pipeline、research-idea、research-proposal、research-router、sr-screener、stats-audit、thesis-literature、thesis-polish-zh、thesis-reviewer | **弱化入口** 章节进度和学校要求；沿用受管结论，只给作者可用建议。 |
| [research-proposal](../../thesis/skills/research-proposal/SKILL.md) | 178 / 4462 | 20 | 有 | thesis-polish-zh | **保留** 开题方案；共享选题证据，预期与实测分离。 |
| [thesis-literature](../../thesis/skills/thesis-literature/SKILL.md) | 519 / 7767 | 16 | 有 | citation-checker、integrity-audit、latex-thesis-zh、literature-review-zh、literature-search、paper-format-agent、sr-screener、thesis-polish-zh | **保留** 本地题录和学位论文综述；复用引用核验。 |
| [latex-thesis-zh](../../thesis/skills/latex-thesis-zh/SKILL.md) | 420 / 25371 | 55 | 有 | beamer-talk、latex-toolkit、paper-polish、paper-writer、review-simulator、thesis-literature、thesis-polish-zh、thesis-reviewer | **精简** 学校模板和多模块诊断；入口只保留任务索引与保真边界。 |
| [thesis-polish-zh](../../thesis/skills/thesis-polish-zh/SKILL.md) | 368 / 5830 | 19 | — | drawio-figures、latex-thesis-zh、paper-polish、presentation-pipeline、thesis-reviewer | **精简** 中文润色；区分局部改写、结构调整和公式模式。 |
| [thesis-reviewer](../../thesis/skills/thesis-reviewer/SKILL.md) | 321 / 6909 | 2 | — | integrity-audit、latex-thesis-zh、result-to-claim、review-simulator、stats-audit、thesis-polish-zh | **保留** 学位评阅；与期刊评审共用证据范围，保留学校标准。 |
| [manuscript-to-word](../../thesis/skills/manuscript-to-word/SKILL.md) | 204 / 12548 | 2 | 有 | citation-checker、latex-thesis-zh、literature-search、paper-format-agent、paper-polish、paper-to-pptx、paper-writer | **保留** 稿件转换；保留源文件保护与公式对照。 |
| [paper-format-agent](../../thesis/skills/paper-format-agent/SKILL.md) | 350 / 2633 | 3 | 有 | beamer-talk、latex-thesis-zh、latex-toolkit、thesis-polish-zh | **保留** 已有文档格式核查；与转换入口按输入输出分流。 |

## presentation

| 技能 | 描述 / 正文 | 引用 | 测试 | 正文提及的其他技能 | 建议与依据 |
|---|---:|---:|:---:|---|---|
| [presentation-pipeline](../../presentation/skills/presentation-pipeline/SKILL.md) | 357 / 2108 | 8 | — | academic-poster、ai-figure-pipeline、beamer-talk、data-plotting、defense-pptx、drawio-figures、paper-pipeline、paper-to-pptx、research-router、thesis-pipeline、tikz-figures | **弱化入口** 媒介选择；任何跳步均须保留数字来源与外发权限。 |
| [academic-poster](../../presentation/skills/academic-poster/SKILL.md) | 395 / 2586 | 2 | 有 | ai-figure-pipeline、beamer-talk、data-plotting、defense-pptx、drawio-figures、literature-review-zh、paper-deep-reader、paper-writer、presentation-pipeline、tikz-figures | **合并工具** 海报设计；共享数字追踪脚本，版式阈值作建议。 |
| [ai-figure-pipeline](../../presentation/skills/ai-figure-pipeline/SKILL.md) | 442 / 6767 | 25 | 有 | beamer-talk、data-plotting、defense-pptx、drawio-figures、presentation-pipeline、submission-package、tikz-figures | **按需分发** 生成式示意图；保持明确外发授权和生成标识。 |
| [beamer-talk](../../presentation/skills/beamer-talk/SKILL.md) | 535 / 2815 | 19 | 有 | academic-poster、defense-pptx、drawio-figures、latex-thesis-zh、latex-toolkit、presentation-pipeline、tikz-figures | **合并工具** 学术报告和学位答辩；共享数字追踪，保留编译检查。 |
| [data-plotting](../../presentation/skills/data-plotting/SKILL.md) | 543 / 3195 | 40 | — | ai-figure-pipeline、drawio-figures、presentation-pipeline、stats-audit、tikz-figures | **保留** 真实数据作图；拆分本地统计图与外部生图权限。 |
| [defense-pptx](../../presentation/skills/defense-pptx/SKILL.md) | 540 / 2580 | 1 | 有 | academic-poster、beamer-talk、data-plotting、drawio-figures、presentation-pipeline、tikz-figures | **保留** 学校模板答辩；保持与通用幻灯片的不同验收条件。 |
| [drawio-figures](../../presentation/skills/drawio-figures/SKILL.md) | 464 / 3927 | 9 | 有 | ai-figure-pipeline、beamer-talk、data-plotting、defense-pptx、presentation-pipeline、tikz-figures | **精简** 可编辑流程图；按输入选择重建或新绘。 |
| [paper-to-pptx](../../presentation/skills/paper-to-pptx/SKILL.md) | 219 / 5306 | 3 | — | defense-pptx、literature-review-zh | **精简** 论文和组会幻灯片；局部修改只加载相关步骤，核验备注溯源。 |
| [tikz-figures](../../presentation/skills/tikz-figures/SKILL.md) | 407 / 5818 | 20 | 有 | ai-figure-pipeline、beamer-talk、data-plotting、defense-pptx、drawio-figures、presentation-pipeline | **保留** 可编译矢量图；按需加载示例库。 |

## 历史合并核对

下列入口文件在基线均可定位。保留模式有助于独立交付，合并后仍须维护模式内部的脚本、字段和链接。表内仅计入口，未把所有参考资料当作每次调用成本。

| 旧名 | 现入口 | 模式文件长度 |
|---|---|---:|
| [drawio-reconstruction](../../presentation/skills/drawio-figures/references/drawio-reconstruction.md) | drawio-figures | 22227 |
| [svg-flowchart](../../presentation/skills/drawio-figures/references/svg-flowchart.md) | drawio-figures | 8448 |
| [plot-from-image](../../presentation/skills/data-plotting/references/plot-from-image.md) | data-plotting | 2655 |
| [reference-verifier](../../research/skills/citation-checker/references/reference-verifier.md) | citation-checker | 5731 |
| [rebuttal-guidance](../../paper/skills/rebuttal-writer/references/rebuttal-guidance.md) | rebuttal-writer | 5565 |
| [formula-normalizer](../../thesis/skills/thesis-polish-zh/references/formula-normalizer.md) | thesis-polish-zh | 9641 |
| [image-description](../../thesis/skills/thesis-polish-zh/references/image-description.md) | thesis-polish-zh | 3315 |
| [benchmark-paper-template](../../paper/skills/tech-paper-template/references/benchmark-paper-template.md) | tech-paper-template | 11755 |
| [train-run](../../research/skills/experiment-run/references/train-run.md) | experiment-run | 4761 |
| [revision-gate](../../paper/skills/paper-polish/references/revision-gate.md) | paper-polish | 7702 |
| [intro-drafter](../../paper/skills/paper-writer/references/intro-drafter.md) | paper-writer | 10253 |
| [section-playbook](../../paper/skills/paper-writer/references/section-playbook.md) | paper-writer | 5715 |
| [verifying-results-before-claiming](../../research/skills/result-audit/references/verifying-results-before-claiming.md) | result-audit | 6355 |
| [idea-evaluator](../../research/skills/research-idea/references/idea-evaluator.md) | research-idea | 14030 |
| [academic-defense-beamer](../../presentation/skills/beamer-talk/references/academic-defense-beamer.md) | beamer-talk | 10400 |
| [repo-analyze](../../research/skills/paper-reproduction/references/repo-analyze.md) | paper-reproduction | 2956 |
| [paper-card](../../research/skills/paper-deep-reader/references/paper-card/workflow.md) | paper-deep-reader | 8885 |
| [reference-metadata-audit](../../research/skills/citation-checker/references/reference-metadata-audit/workflow.md) | citation-checker | 6339 |
| [data-availability](../../paper/skills/submission-package/references/data-availability/workflow.md) | submission-package | 4136 |
| [journal-figures](../../presentation/skills/data-plotting/references/journal-figures/workflow.md) | data-plotting | 12613 |
| [deep-research](../../research/skills/literature-review-zh/references/deep-research/workflow.md) | literature-review-zh | 9893 |
| [figure-designer](../../presentation/skills/presentation-pipeline/references/figure-designer/workflow.md) | presentation-pipeline | 7430 |
| [pre-submission-reviewer](../../paper/skills/review-simulator/references/pre-submission-reviewer/workflow.md) | review-simulator | 13836 |
| [chapter-structure-refactor](../../thesis/skills/thesis-polish-zh/references/chapter-structure-refactor/workflow.md) | thesis-polish-zh | 4161 |
| [setting-up-reproducible-analysis](../../research/skills/experiment-run/references/setting-up-reproducible-analysis/workflow.md) | experiment-run | 5420 |
| [investigating-anomalous-results](../../research/skills/safe-debug/references/investigating-anomalous-results/workflow.md) | safe-debug | 7742 |
| [venue-evidence-audit](../../research/skills/experiment-plan/references/venue-evidence-audit/workflow.md) | experiment-plan | 4816 |
