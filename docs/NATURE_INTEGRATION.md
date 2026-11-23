# nature-skills 功能对照

来源为 [nature-skills 的本地副本](https://github.com/Yuan1z0825/nature-skills/tree/14ca69710cae192325395a380e9cdd4ae5d9d0c8)。移植代码保留单项来源记录和随附许可证。下表反映精简后的入口和迁移状态。

| 上游 | ResearchBox | 落地 |
| --- | --- | --- |
| `nature-academic-search` | 已退出 ResearchBox | 本轮移除原 `literature-discovery` 入口及资源 |
| `nature-citation` | 已退出 ResearchBox | 本轮移除原 `journal-citation-search` 入口及资源 |
| `nature-data` | `submission-package` 的 data-availability 模式 | 移植数据和代码共享、访问说明、持久标识符和 FAIR 审计 |
| `nature-downloader` | `literature-download` | 移植开放获取、机构和出版社入口，以及附件下载核验。验证码交由用户在浏览器完成 |
| `nature-experiment-log` | 已退出 ResearchBox | 本轮移除原 `experiment-log` 入口及资源 |
| `nature-figure` | `data-plotting` 的 journal-figures 模式 | 移植 Python / R 绘图、期刊图件和多面板 QA。第三方演示图库留在上游查阅 |
| `nature-image2ppt` | 已退出 ResearchBox | 本轮移除原 `image-to-pptx` 入口及资源 |
| `nature-literature-pipeline` | 已退出 ResearchBox | 本轮移除原 `literature-digest` 入口及资源 |
| `nature-paper-card` | `paper-deep-reader` 的 paper-card 模式 | 移植页码准备脚本、证据卡与交付审计 |
| `nature-paper-to-patent` | `paper-to-patent` | 移植中文交底书、专利草稿、权利要求检查与 DOCX 生成 |
| `nature-paper-trans` | `paper-pdf-translation` | 移植逐页翻译、图像接收、审阅与合成 PDF 流程 |
| `nature-paper2ppt` | `paper-to-pptx` | 移植论文类型叙事、出处和演讲备注要求、PPTX 质量脚本 |
| `nature-paper2word` | `manuscript-to-word` | 移植 Markdown 到可投稿 Word 的编译工作流与版式核验 |
| `researchwrite` | `research-proposal` | 移植开题、研究计划、申请书、修订及交付门槛 |
| `nature-reader` | `bilingual-paper-reader` | 移植段落对齐、图表和公式保真、来源映射 |
| `nature-social-science` | 已退出 ResearchBox | 本轮移除原 `social-science-research` 入口及资源 |
| `nature-ref-verifier` | `citation-checker` 的 reference-metadata-audit 模式 | 移植多源逐字段核对、作者变化、卷年冲突与 Zotero 工作流 |
| `nature-writing` | `paper-writer` | 原有章节写作，增加广受众期刊摘要范式 |
| `nature-polishing` | `paper-polish` | 原有保真润色，增加已发表文章的论证样式参考 |
| `nature-response` | `rebuttal-writer` | 原有逐点回应，增加 LaTeX 回信引文与清稿、标改稿一致性检查 |
| `nature-reviewer` | `review-simulator` | 原有模拟评审，增加各份报告冻结后的内部事实核对 |
| `nature-statistics` | `stats-audit` | 原有统计审计，增加 Nature Article 统计报告检查 |
| `nature-paper-xray` | `paper-deep-reader` | 原有逐图表精读、算例和方法拆解，补充证据边界检查 |
| `nature-shared` | 按需内嵌 | 各技能随包附带自己使用的术语表或期刊规则 |

## 运行条件

- 全文获取与实际学术搜索取决于网络、机构或 API 权限。按技能内文档配置，核对各数据源的限制。
- 翻译 PDF 需要图像生成与逐页验收。
- `manuscript-to-word` 通过 `md-to-word` 编译，`journal-figures` 的 R 模式需要 R 和使用到的 R 包。
- Repo 之外独立运营的 Nature Skills 网页服务不在本地原始代码中。ResearchBox 网站提供项目介绍、手册、目录和合成流程演示，科研任务由本地 Agent 执行。
