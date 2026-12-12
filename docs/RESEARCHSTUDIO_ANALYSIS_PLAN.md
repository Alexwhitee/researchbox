# ResearchStudio 对 ResearchBox 的借鉴分析计划

对照本地 ResearchStudio `2606133` 与 ResearchBox `8699519`。分析以现有技能能否更可靠地完成同一任务为准，优先验证两个方向：**IdeaSpark 的审查失效机制**和 **Paper2Assets 的跨产物素材复用**。其次检查海报交付和查新召回。视频、博客和 Reel 的价值取决于实际传播需求。

## 1. 对照范围与初步判断

| 优先级 | ResearchStudio 机制 | ResearchBox 基线与待确认增量 |
| --- | --- | --- |
| P1 | **IdeaSpark** 把审查请求绑定到输入和提示的具体版本，对核心变更重新检查，并保存修订回执。 | `research-idea` 已有候选筛选、反证、查新、独立审查和实质改写后重查。核实失败是否主要出在续跑时误用旧审查、用户约束在阶段间丢失，或可执行的反证被文字判断替代。若成立，优先扩展现有审查记录。 |
| P1 | **Paper2Assets** 以稳定版块和图表 ID 连接多个产物，记录图注来源、证据及源 PDF 摘要值。 | `paper-deep-reader` 已有 `source_map.json` 与视觉清单，`academic-poster` 和 `paper-to-pptx` 各有交付路径。核对两者能否消费现有阅读产物，再判断是否需要补图表 ID、适用版块或源版本字段。 |
| P2 | **Scoop Check / Paper Search** 以问题、机制、洞见、应用四轴筛选，用方法签名检索，再回到全文给出差异。 | `research-idea` 已有候选级查新，`literature-search` 已有检索与可审计文献池。比较机制优先召回、跨源去重、失败状态及证据浓度。重合轴数可以筛候选，最终判定应保留具体机制差异和证据深度。 |
| P2 | **Paper2Poster** 从 HTML 派生 PDF、PNG 和可编辑 PPTX，并设版面及交付检查。 | `academic-poster` 已能原生生成可编辑 PPTX，且有文字预算和数字溯源。重点比较输出一致性和编辑后重导出成本，保留原生 PPTX 作为对照。 |
| P3 | **Paper2Video / Paper2Blog / Paper2Reel** 把同一论文变成视频、双语博客和互动页面。 | 核查 `presentation-pipeline`、精读和双语阅读的产物能覆盖多少传播需求。先估算现有 PPTX 加讲稿或静态页面的成本，再核查多媒体时间轴、渲染、配音、托管和素材许可。 |

ResearchStudio 取证入口：[IdeaSpark](../../other/ResearchStudio/ResearchStudio-Idea/skills/idea_spark/SKILL.md) · [选题评测](../../other/ResearchStudio/ResearchStudio-Idea/evaluation/README.md) · [Scoop Check](../../other/ResearchStudio/ResearchStudio-Idea/skills/scoop_check/SKILL.md) · [Reel 五个技能](../../other/ResearchStudio/ResearchStudio-Reel/README.md)

ResearchBox 对照入口：[研究选题](../research/skills/research-idea/SKILL.md) · [文献检索](../research/skills/literature-search/SKILL.md) · [论文精读](../research/skills/paper-deep-reader/SKILL.md) · [学术海报](../presentation/skills/academic-poster/SKILL.md) · [论文转 PPTX](../presentation/skills/paper-to-pptx/SKILL.md) · [汇报路由](../presentation/skills/presentation-pipeline/SKILL.md)

## 2. 执行步骤

1. **核对入口与实际交付。** 从两个仓库的 `SKILL.md` 追到脚本、模板、校验和测试。对每项能力记录正常入口、必需输入、落盘产物、下游消费者、失败状态和外部依赖。把仅写在说明里的行为标记为待验证，把已存在等效实现的项目映射到现有技能。
2. **定位最小借鉴点。** Idea 侧追 `run.py` 的请求、提交、修订和失效路径，逐项对照 ResearchBox 的候选级查新和审查记录。Reel 侧追 `build_package.py` 的图表 ID、来源和清单，到第一个下游消费者为止，明确 ResearchBox 现有产物中哪些字段够用。海报侧沿两边正常入口核对导出和渲染验证。
3. **同样本比较。** 固定输入、文献快照、模型及预算，在临时目录运行现有基线与候选做法。确定性校验先执行，语义质量由盲评和出处复核评估。记录模型调用、耗时、人工修正、降级原因和生成物。若依赖或授权不足，登记可运行边界，并将对应结论标为静态判断。
4. **明确采用决策。** 每条建议写明具体增益、复现证据、一次性改动与长期维护成本。给出沿用现状、扩展现有技能、按需外接或暂缓的决策。若建议进入实施，列出实际入口、受影响文档、迁移或兼容要求及最小回归测试。

实现入口：[IdeaSpark 运行脚本](../../other/ResearchStudio/ResearchStudio-Idea/skills/idea_spark/scripts/run.py) · [质量流程](../../other/ResearchStudio/ResearchStudio-Idea/skills/idea_spark/references/quality-flow.md) · [素材包构建](../../other/ResearchStudio/ResearchStudio-Reel/skills/paper2assets/scripts/build_package.py) · [ResearchBox 查新规则](../research/skills/research-idea/references/novelty-check.md) · [ResearchBox 审查轮次](../research/skills/research-idea/references/review-rounds.md)

## 3. 样本与验收

| 样本 | 观察指标 | 采用门槛 |
| --- | --- | --- |
| **选题与查新**。同一文献快照下使用三份小样本，分别包含精确机制近邻、跨术语机制近邻和全文不可得的最接近工作。另对同一候选做标题修改与核心机制修改。 | 近邻召回、全文出处定位、创新差异表述、原始资源上限保留、审查回执是否失效。 | 找回基线漏掉的真实近邻，或拦住基线会复用的过期审查。核心机制变更触发相关复核，标题修改保留无关审查，缺全文时收缩结论。 |
| **论文素材复用**。选一篇本地可用、含方法图、主要结果、消融和局限的论文，用它分别产出海报和汇报 PPTX，再替换一次源版本。 | 重复抽取次数、图表及数字出处、结论措辞与适用范围一致性、旧素材失效、人工修正次数。 | 两种产物能共用可回溯的素材，关键数字和图表能定位到页码或图表编号，替换源版本后能识别旧素材，且省下重复抽取或人工核对。 |
| **海报交付**。同一内容、尺寸与图源，对比原生 PPTX 和 HTML 派生路径。 | PDF/PNG/PPTX 中的裁切、字号、公式、字体、元素可编辑性，以及修改后重导出耗时。 | 派生路径能通过真实渲染及可编辑性检查，并在多格式交付上减少返工。 |
| **传播交付**。同一份素材对比最小可分享产物与带同步时间轴的 Reel。 | 数字与限定语一致性、可离线交付性、外部服务依赖和持续维护成本。 | 有明确的传播场景，且交互同步或多格式打包的收益可从样本中复现。 |

这些样本用于发现缺口和回归。只有需要判断总体选题质量时，再扩大盲评样本。上游选题评测来自 ICLR Oral 标题衍生的问题种子，需先核对方法泄漏、评分者偏差和任务分布，再判断它对日常选题的参考价值。 [选题评测口径](../../other/ResearchStudio/ResearchStudio-Idea/evaluation/README.md)

## 4. 实施边界与分析交付

- 优先复用现有 skill 和产物；传播端沿用论断账本或原文所允许的断言范围。待证假设、证据不足或原文限定都要随产物传递。 [ResearchBox 保真规则](../contracts/FIDELITY.md) · [论断账本](../contracts/CLAIM_LEDGER.md)
- 审查版本可用指纹和最少记录定位。ResearchBox 现有脱敏要求适用于用户研究构想和资源约束。评估外部连接器时记录传输字段、宿主要求和离线降级方式。
- 若进入代码或素材复用，逐项核对外部依赖、字体、图标、演示素材和模型服务条款，并沿用 ResearchBox 的来源记录。ResearchStudio 根 MIT 是仓库级起点。 [ResearchStudio 许可证](../../other/ResearchStudio/LICENSE) · [ResearchBox 来源与许可证](../LICENSES.md)
- 最终提交一份证据对照与取舍表，附双方版本、脚本或测试位置、样本输入和复现记录。优先完成 Idea 审查失效与共享素材两个对照，再决定是否扩大到完整传播链。
