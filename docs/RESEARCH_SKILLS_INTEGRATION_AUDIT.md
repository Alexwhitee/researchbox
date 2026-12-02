# ResearchBox 对 `research-skills/` 的吸收审计

审计日期 2026-12-02。对象是本地 `research-skills/` 的 10 个仓库和当前 ResearchBox 工作区。

## 结论

**通用科研主干已经吸收得较充分，几个有明确产出的工作流仍然缺失。** ResearchBox 已能串起文献检索、论断与证据核验、实验计划和运行、写作复审、投稿合规与图表交付。它对通用论文写作、中文学位论文、图表制作和系统综述筛选的覆盖较深。最值得补齐的是**稿件驱动的选刊、实证分析的数值与行为验收、系统综述纳入后的证据处理**。基金申请、社科因果估计和医学专门方法的投入应按实际课题决定。

把 ResearchBox 做成主要科研入口，宜保留现有 49 个技能的组织方式。先在现有入口增加可独立验收的模式，明确每个模式接收什么、产出什么、何时降级。一个能用同一份证据完成选刊、合规或综述交接的流程，比增加一批职责重叠的入口更能改善日常使用。 [ResearchBox 证据交接](../contracts/CLAIM_LEDGER.md) · [现有技能精简记录](SLIMMING.md)

## 1. 审计口径

- **覆盖判定。** 同时核对可被触发的入口、输入输出、可执行脚本或模板、失败时的降级规则、代码测试与来源。直接改编以 `PROVENANCE.md` 为证，其他相同能力记作功能等价。能读论文中的统计结果、能画相应图、能审计一项已经完成的分析，与能自己执行并复核该分析是三个层次。
- **清点边界。** 10 个仓库的 Git 索引共登记 **1,924** 个 `SKILL.md` 路径，工作树可直接读取 **1,899** 个。按 Git blob 跨仓去除字节完全相同的文件后为 **1,897** 个。该数包含内嵌参考 skill、合集与插件副本，语义相似的实现也可能分别计数。ResearchBox 的 **49** 是安装器发现的用户入口，两个数字衡量的是不同对象。
- **版本边界。** ChineseResearchLaTeX 是稀疏检出，索引有 26 个入口，工作树仅展开 `paper-select-journal`。其余按本地 Git 索引、上游 README 与 ResearchBox 的来源记录交叉判断。AERS 的 `skills/69-Paper-WorkFlow` 是 Git 子模块指针，当前目录未展开，该项编排能力以本地根说明和 README 为证，执行实现没有核验。
- **验证边界。** 大型合集按职责及典型实现抽检，重点看技能、契约、脚本和测试，不按目录数量计覆盖率。结论基于当前本地副本，运行证据见末节。

## 2. 十个来源逐仓对照

| 本地来源与版本 | 入口清点¹ | ResearchBox 覆盖 | 优先补什么 |
| --- | ---: | --- | --- |
| [Auto-Empirical-Research-Skills（AERS）](../../research-skills/Auto-Empirical-Research-Skills/README.md) `799e12b` | 1,262 / 1,262 | **部分等价。** `research-idea`、实验卡、运行清单、结果审计和论文流水线覆盖通用外层。跳过某阶段和恢复有现成基础。尚未发现可直接调用的面板识别、因果估计、诊断与再生表格闭环。 | 优先借数值真值加行为评测的设计。确有社科课题时再接一种实证分析后端。 |
| [ChineseResearchLaTeX](../../research-skills/ChineseResearchLaTeX/README.md#-skills) `a2bf468` | 26 / 1 | **核心部分直接改编。** 文献池与 manifest、文献综述、引用语义校验、科研选题都有明确来源。ResearchBox 的学位论文和开题也有单独能力。缺口在国内基金专用链、模板迁移与选刊候选发现。 | 先补选刊。需做国自然时，借鉴申请代码、立项依据、研究内容、研究基础和申报整稿质检所形成的专用交付。 |
| [Research-Paper-Writing-Skills](../../research-skills/Research-Paper-Writing-Skills/research-paper-writing/SKILL.md) `77e7c2c` | 1 / 1 | **大部分功能等价。** 分节写作、段落职责、证据约束、图表叙事与审稿已分布在现有技能。原包在每节写完后逐段反向提纲的流程，比单独检查句子更具体。 | 在用户要求诊断逻辑或段落衔接时按需使用反向提纲，无需并入完整范例库或重复的章节手册。 |
| [academic-humanizer](../../research-skills/academic-humanizer/SKILL.md) `94b88b2` | 1 / 1 | **论文部分等价。** 英文 `paper-polish` 有保真、作者范文风格及限定校准，中文 LaTeX 有主张前置与去模板化。ResearchBox 的通用开题能检查科学可行性，原包的基金愿景与可行性写法仍有独特增量。 | 借鉴「目标→可行性证据→失败预案」和保留有根据的愿景，放进基金模式。避免把个别标点偏好变成通用规则。 |
| [academic-research-skills-codex（ARS-Codex）](../../research-skills/academic-research-skills-codex/README.md) `d300ddc` | 2 / 2 | **通用治理已大量吸收，运行层只部分等价。** `sr-screener`、`integrity-audit`、`review-simulator`、`submission-package`、`paper-pipeline` 均登记了 ARS 家族来源。这个 Codex 发行版还有统一路由、可选运行时、阶段回执、校验、版本及工作流上下文，来源登记不能证明与当前发行版同步。 | 借阶段交接验收与失效规则。保留现有轻量工具链，按需补稿件和实验证据的接口测试。 |
| [codex-claude-academic-skills](../../research-skills/codex-claude-academic-skills/README.md) `7ed6377` | 24 / 24 | **写作和办公部分大体等价。** 三个主技能之外还有 21 个内嵌参考技能。ResearchBox 有论文阅读、可编辑 PPT、Word 转换和格式审查。光电科研的 MATLAB/Octave、传感信号及科学计算执行属于专门能力，目前没有等价整包。 | 常用交付只补「论文精读到 Word 阅读报告」的交接配方。光电或 MATLAB 有真实课题时再按需引用外部工具。 |
| [figures4papers](../../research-skills/figures4papers/scientific-figure-making/SKILL.md) `daa2833` | 1 / 1 | **主要功能等价。** `data-plotting` 已有图型决策、论文样式、可视检查、矢量导出，还有示意图和读者检查入口。增量主要是可读的真实多面板示例、共享图例和一套参考视觉样式。 | 用自有数据重做一个可复现的多面板示例，优先验证字号、共享图例、灰度与导出一致性。 |
| [journal-recommender](../../research-skills/journal-recommender/SKILL.md) `407aff1` | 1 / 1 | **核心入口缺口。** ResearchBox 能对指定 venue 查规则，能按期刊分区过滤检索到的论文，但当前安装入口没有把作者偏好和稿件画像转成候选期刊短名单的独立模式。 | 借作者成本、时限、收录偏好及风险字段。摘要推断档位与「保底」标签不宜沿用。 |
| [medical-research-skills](../../research-skills/medical-research-skills/README.md) `e12621d6` | 605 / 605 | **通用部分覆盖，领域执行覆盖有限。** PubMed 检索、初始证据审读、双人筛选、PRISMA 筛选计数、临床论文汇报已经具备。纳入后提取、逐研究偏倚评估、效应综合、专门医学报告与临床工作流仍有独特任务。 | 先补适用于一般研究的纳入后证据表和人工复核记录。临床审批、患者数据、专业决策及湿实验能力保留专门工具与合格人员的边界。 |
| [sci-select](../../research-skills/sci-select/SKILL.md) `e9ccef1` | 1 / 1 | **候选发现缺口，已知目标的合规部分重叠。** 稿件画像、相似论文召回、按发文量归一、专科刊单独召回、ISSN 身份与来源状态都有具体脚本或契约。ResearchBox 没有同等的稿件选刊证据包。 | 作为统一选刊模式的主要参考。候选由相似论文与官方范围支撑，分区和费用作为独立字段。 |

¹ 「索引路径 / 工作树可读路径」。ARS-Codex 两个 `SKILL.md` 字节相同，分别供独立部署和插件部署。AERS 的 1,262 个路径有 1,236 个不同 blob，包含收编项目。此处没有将跨合集转引的同源能力重复计为独立增量。

## 3. 高价值差距

### P1｜选刊接在投稿合规之前

现有 `venue-compliance` 从**已确定**的期刊、会议、年份和稿件阶段起步。它有政策来源模板、未知状态、双盲扫描及一个脚本化示范配置。现有 `literature-search` 的期刊等级功能是给**检索返回的论文**补元数据和筛选，缺少以稿件为输入的期刊候选检索。两者都能复用，论文候选与期刊候选的输出需要明确区分。 [ResearchBox 的 venue 输入契约](../paper/skills/venue-compliance/SKILL.md) · [ResearchBox 期刊等级过滤说明](../research/skills/literature-search/references/journal_metrics.md)

三个来源可以合成一条流程。借 `journal-recommender` 的作者约束，借 ChineseResearchLaTeX 的近期同主题论文与逐刊核验，主契约采用 `sci-select` 的画像、双路召回、官方范围和来源状态。源项目之间有实质分歧，`journal-recommender` 会按摘要推断分区并给保底档，`sci-select` 明确限制将分区或影响因子当作稿件适配或录用保证。以主题与文章类型证据为主，同时把费用、时间、收录和分区分别报告。 [journal-recommender 的偏好与分档](../../research-skills/journal-recommender/SKILL.md) · [ChineseResearchLaTeX 选刊流程](../../research-skills/ChineseResearchLaTeX/skills/paper-select-journal/SKILL.md) · [sci-select 的证据契约](../../research-skills/sci-select/SKILL.md)

**最小实现和验收。** 在 `paper-pipeline` 增加「目标未定」的按需模式，复用现有文献检索能力构建短名单。每个候选交付刊名、可确认的 ISSN、近期相似论文、官方 Scope 与文章类型、证据日期、费用或收录来源及缺项。作者选定目标后交给 `venue-compliance`。初版用同名异刊、综合大刊的体量偏差、官方页面不可读、来源超时和零命中五个离线场景检验。来源失败与实际零命中应得到不同结果，未知状态无法升格为「已核验」。`sci-select` 的语料和评分脚本可以作为验收设计参考，其说明明确要求专家标签完整后才发表准确率。 [小样本评测说明](../../research-skills/sci-select/references/benchmarking.md)

### P1｜把真实结果与失败场景纳入验收

AERS 把**估计量是否得到预期数值**和**模型有没有做出危险解释**分开。数值基准目录有已知真值和参考实现，行为评测目录区分硬断言与需人工阅查的条件。基准文档明确参考执行结果代表参考实现，技能驱动的 Agent 得提交自己生成的结果才可评分。ResearchBox 当前 lint、契约测试和合成检索演练主要验证结构、状态与证据交接。新无人值守模式还验证了停止、恢复和候选预算，但运行正确和统计解释正确需要分别验收。 [AERS 数值基准](../../research-skills/Auto-Empirical-Research-Skills/benchmark/README.md) · [AERS 行为评测](../../research-skills/Auto-Empirical-Research-Skills/eval-harness/README.md) · [ResearchBox 当前演练](walkthrough/WALKTHROUGH.md)

**最小实现和验收。** 沿用现有演练目录加两个独立夹具。一例验证配对结果、基线公平与预期数值，另一例注入复用测试集、错误样本单位或失效产物，要求挡住正式论断。按现有实验卡、运行清单和账本验收关键文件和数值范围，同时单列哪条学术解释需要人工判断。真实项目验收时记录具体材料、运行环境和依赖版本。这样可以检验新功能质量，又能拿来评估后续是否值得扩大医学或社科覆盖。 [现有实验结果审计](../research/skills/result-audit/SKILL.md) · [现有统计审计](../paper/skills/stats-audit/SKILL.md)

### P1｜补上系统综述筛选后的证据交接

ResearchBox 的 PubMed 检索、医学查询规划、双人筛选、试筛校准、联合排除复查、裁决和 PRISMA 计数有现行入口。现有 `sr-screener` 明写纳入研究的数据提取在其范围之外。它将偏倚评估和元分析请求路由到 `literature-review-zh` 的深度研究模式，但该模式的主要交付是检索、选材和题目级综合。其文献摘录与分析指导尚无逐研究、结局、时间点与来源页码的一套落盘契约，也未见对应的偏倚记录和定量综合执行闭环。ARS-Codex 的深度研究包与医学合集在这一区间有专门工作流，应在这里取材。 [筛选技能边界](../paper/skills/sr-screener/SKILL.md) · [现有综述模式](../research/skills/literature-review-zh/references/deep-research/workflow.md) · [ARS-Codex 综述工作流](../../research-skills/academic-research-skills-codex/skills/academic-research-suite/ars/deep-research/WORKFLOW.md) · [医学合集](../../research-skills/medical-research-skills/README.md)

**最小实现和验收。** 从 `sr-screener` 最终纳入清单读稳定研究 ID，输出带页码或表格定位的提取表、双人差异表和按研究设计选择的偏倚评估记录，允许「未报告」「无法确认」「待仲裁」。先用品质已知的公开或合成夹具检验重复队列、相同研究多篇文章、不同随访时间、单位不兼容和无法读取全文。定量合并只在专门的统计流程和人员复核齐备时开启。把 `sr-screener` 的路由文字与实际能力同步，避免用户以为正文综述已完成纳入后统计。 [ResearchBox 当前检索边界](../research/skills/literature-search/references/tier_decision.md) · [医学合集元分析任务入口](<../../research-skills/medical-research-skills/scientific-skills/Data Analysis/meta-analysis/SKILL.md>)

### P2｜按领域补专门执行流程

- **社科实证。** ResearchBox 有通用可复现配置和结论账本，旧 `social-science-research` 入口已明确移出。AERS 有按研究设计组织的资料和面板、断点、工具变量等数值任务。适合从用户常做的一个设计起步，用已经批准的数据和单一后端输出估计结果、诊断、稳健性表与来源，随后接入 `result-audit`。首例可用合成面板验证错误估计能被发现。避免让三个语言后端和所有估计器同时成为维护负担。 [ResearchBox 精简记录](SLIMMING.md) · [AERS 方法与后端目录](../../research-skills/Auto-Empirical-Research-Skills/README.md) · [ResearchBox 可复现执行模式](../research/skills/experiment-run/references/setting-up-reproducible-analysis/workflow.md)
- **基金和开题。** `research-proposal` 已支持基金申请文本、证据表、论证结构和可行性评审。有新增价值的是 ChineseResearchLaTeX 的国自然专用交付，以及 `academic-humanizer` 为基金文本保留有证据的愿景、核对目标与可行性、查目标间依赖和备选方案的做法。实施时选一个具体项目线，用作者提供的最新正式要求，验收一份真实结构的脱敏或模拟申请。 [现有基金入口](../thesis/skills/research-proposal/SKILL.md) · [国自然技能清单](../../research-skills/ChineseResearchLaTeX/README.md) · [academic-humanizer 的基金模式](../../research-skills/academic-humanizer/SKILL.md)
- **图表、Office 和论文写作。** 先补小而可操作的例子。多面板图用同一份自有数据一键出 PDF/SVG 与预览。反向提纲从真实段落提取主题句并核对支撑关系。读书报告用 `paper-deep-reader` 的证据与位置接 Word 输出。图表版式、正文写法和 Office 工具已有成熟入口，继续使用这些入口可减少安装后的选择成本。 [刊图技能](../presentation/skills/data-plotting/SKILL.md) · [反向提纲步骤](../../research-skills/Research-Paper-Writing-Skills/research-paper-writing/SKILL.md) · [办公技能的读书报告配方](../../research-skills/codex-claude-academic-skills/office-academic-skill/SKILL.md)

### P2｜移植 ARS 交接检查，控制运行时耦合

ARS-Codex 将作业许可、证据文件、阶段回执与恢复前检查一起记录，并为可疑状态保留未验证标记。ResearchBox 已有 `PIPELINE.md`、论断账本、独立运行清单和可选的无人值守恢复。这些能力分散在不同入口，尚无同时覆盖普通论文研究链的统一交接检查。优先增加对入口条件、已审证据范围、过期来源及缺授权的验收场景。保留现有审稿与探索入口，平台专用 Hook、固定团队编排和跨模型传输只在确有需求时另行评估。 [ARS-Codex 运行时与交接说明](../../research-skills/academic-research-skills-codex/README.md) · [ResearchBox 续接入口](../research/skills/experiment-pipeline/SKILL.md) · [ResearchBox 无人值守说明](../research/skills/research-explore/references/unattended-probes.md)

## 4. 来源登记与采用边界

- **已有来源记录要跟到具体版本。** ResearchBox 根级 `LICENSES.md` 把旧 `academic-research-skills` 标成「MIT（旧 README）」。本地 `academic-research-skills-codex` 随仓许可证标为 **CC BY-NC 4.0**，ResearchBox 的 `paper-pipeline` 来源记录也已注明其所读的 ARS 条款。两项对应的仓库、时期和文件范围可能不同，应记录具体版本与实际采用文件。仅有同名技能或相近工作流不足以认定当前版本的采用关系。 [ResearchBox 根级记录](../LICENSES.md) · [ResearchBox 流水线来源记录](../paper/skills/paper-pipeline/PROVENANCE.md) · [本地 ARS-Codex 许可证](../../research-skills/academic-research-skills-codex/LICENSE)
- **合集外层授权和捆绑数据分开核对。** AERS 外层是 CC BY-SA 4.0，其作者的审计表还标出了不同收编项目的授权和未知项。figures4papers 根级许可证为 CC BY-NC 4.0。sci-select 脚本为 MIT，复用其期刊索引时仍要核对字段来源与再分发说明。journal-recommender 本地根目录未找到许可证文件，借鉴流程时优先用自己的描述和实现。 [AERS 来源审计](../../research-skills/Auto-Empirical-Research-Skills/docs/LICENSE_AUDIT.md) · [figures4papers 许可证](../../research-skills/figures4papers/LICENSE) · [sci-select 数据来源](../../research-skills/sci-select/references/data-sources.md)
- **保留 ResearchBox 的研究保真边界。** 润色任务用作者材料与证据检查，保留必要的限定和披露。软件执行保持出处、环境、版本与结果的可追溯性。医学生物专门能力根据实际项目及相应专业监督评估，通用科研主干优先复用公开和合成资料。 [ResearchBox 保真规则](../contracts/FIDELITY.md)

## 5. 建议推进顺序与实际验证

1. **先做两个通用增量。** 投稿前选刊和真实结果验收可独立交付。前者闭合写作与投稿的衔接，后者用来判断后续引入内容是否可靠。
2. **再补系统综述交接。** 先完成按研究和结局定位的提取、人工偏倚复核和数据可合并性检查。组会与写作从同一份已复核证据表取数。
3. **用课题选择扩展方向。** 如果近期要申基金，就加一个具体项目线。如果近期做面板政策评估，就加一个实证设计。其余高重叠来源保留为参考，由现有入口按需读取。

本次实测 ResearchBox 安装清单为 49 个技能。跑了严格 lint，含共享文件核对与契约单测。逐仓清点了 Git 索引与工作树，并对照了 ARS-Codex 与 ResearchBox 的相应筛选脚本。真实数据库检索、专业医学分析、AERS 多后端估计、真实 GPU 和各源技能的模型表现未在本轮运行。部分仓库只有稀疏检出或未展开的子模块，其证据边界已在上文注明。

本次新增此报告。各仓库的代码与技能正文沿用审计开始时的工作区版本。
