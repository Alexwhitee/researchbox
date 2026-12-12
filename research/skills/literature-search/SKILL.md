---
name: literature-search
description: Use when the user wants to find academic papers, build an auditable literature pool, find references that support a claim, or insert verified citations into a .docx/.tex manuscript. Multi-source search (OpenAlex, Semantic Scholar, Crossref, PubMed, arXiv, OpenReview, Chinese NSSD/yiigle), saturation estimate, DOI cross-verification and a hallucination gate. 触发：找文献、文献检索、查文献、搜论文、中文核心/CSSCI 文献、期刊分区筛选、检索式导出、这个观点有文献支撑吗、插入引用、加参考文献。
metadata:
  stage: literature
---

# literature-search：文献检索与引用核验

## Overview

四种模式，一套证据链：**检索 → 去重 → 验证 → 才能引用**。任何一条文献都必须来自某个学术 API 的真实返回；没有检索记录的条目标为 `unchecked`/`UNVERIFIED`，不算已验证，更不会被插入论文。API 返回的是候选，不是结论；相关性由你（或作者）判断。

| 模式 | 用在什么时候 | 入口 |
|---|---|---|
| A 快速检索 / 系统检索 | 摸清一个主题、写背景、为综述备料 | `scripts.agent_search`（无头）或下文 A 流程 |
| B 可审计文献池 | 多条查询、要留下“哪条查询找到哪篇”的记录，交给下游综述 | `scripts/pool/search_runner.py` + `scripts/pool_table.py` |
| C 观点支撑 | 给一段话/一个论断找真实文献 | `scripts/cite/search_papers.py` + `verify_paper.py` |
| D 引用插入（有门控） | 在 `.docx`/`.tex` 里加引用 | `scripts/cite/insert_citations_*.py`，门控 `audit_no_hallucination.py` |

## When to use

- 找文献、扫一遍主题、查中文核心/CSSCI 文献、按中科院分区/JCR/SJR 筛期刊。
- 要一张可复核的文献池（标题、作者、年份、DOI、来源、命中的查询、验证状态）。
- 导出各数据库的检索式（PubMed/WOS/Scopus/知网/万方等），给系统综述备料。
- 给论断找文献，或往稿子里补引用。

## When NOT to use

- 综述级的调研与综合：用 `literature-review-zh`（深度调研模式）（本技能只负责“找到并核实”）。
- 核查一份**已经写好**的 `.bib`/参考文献列表：用 `citation-checker`（逐条多源核对，列冲突类型）。
- 核对正文论断是否真被所引文献支持：用 `integrity-audit`；本技能的模式 C 只回答“有没有文献可能支撑”。
- 学位论文的 BibTeX/Zotero 管理、`\cite` 插入：用 `thesis-literature`。
- 精读单篇论文：用 `paper-deep-reader`。撰写综述正文：用 `literature-review-zh`。
- 正式系统综述的双盲筛选与 PRISMA：用 `sr-screener`。
- 概念解释（“X 是什么”）：直接回答，不检索。

已经定位到文献、需要取得可授权访问的全文时，用 `literature-download`。

明确点名 DeepXiv、需要从 arXiv 补候选或按论文实验章节做 baseline 比较时，读 [DeepXiv 补检索模式](references/deepxiv.md)。使用已配置的令牌，保留检索结果作为候选，再走去重与来源核验。

## 先决条件与降级

- Python 3.9+。依赖见 `requirements.txt`（`pyalex`、`semanticscholar`、`biopython`、`arxiv`、`requests`、`PyYAML`、`Jinja2`；插入 `.docx` 另需 `python-docx`）。缺包时先在虚拟环境里 `pip install -r requirements.txt`，不要装进全局。
- API key（OpenAlex、Semantic Scholar、NCBI 邮箱、Crossref 邮箱）都免费，放在 `~/.paper-search-pro/config.yaml`，获取方法 `See: references/setup.md`。**不要把 key 写进任何输出或日志。**没有 key 也能跑：OpenAlex 会限流（HTTP 429），脚本退回 Semantic Scholar 并在 stderr 说明，此时结果会变少，要如实告诉用户。
- 网络不通时只能做离线部分（去重、文献池表格、格式化、审计账本对账），不能声称“已验证”。
- 某步骤被跳过（预算、数据为空、用户选择）时，说清：跳了什么、为什么、少了什么、怎么补。

## 模式 A：检索

**选档位**（先说结论和理由，`See: references/tier_decision.md`）：

| 档位 | 耗时 | 篇数 | 何时 |
|---|---|---|---|
| Quick | 5–8 分钟 | 20–60 | “查一下”“几篇”，快速摸底 |
| Standard（默认） | 10–17 分钟 | 60–180 | 摸清主题、写背景 |
| Deep | 30–45 分钟 | 180–400 | 写综述 |
| Audit | 2–3 小时 | 400–1000+ | 系统综述准备；先说明局限并得到确认 |

**调用方是另一个 agent 时**走无头通道，一条命令得到确定性底线（多策略检索、去重、启发式相关度、饱和信号），输出一个 JSON：

```bash
PYTHONPATH=<本技能目录> python -m scripts.agent_search "<query>" --year-min 2022 --limit 20 > result.json
```

信封结构、全部参数、退出码见 `references/agent_mode.md`。它给的是**底线**：启发式相关度分不出一篇文章是否真的相关，真实检索里要再用自己的语义判断打分（`references/rcs_rubric.md`），必要时用引用追溯扩展（`references/citation_chasing.md`）。

**需要人读的报告时**按下面的步骤，每步需要细节时再读对应参考文件：

1. **规划查询**（`references/query_planner.md`）。写成“概念块”，不是词表：同义词放 OR 组，2–3 个块用 AND 连接，短语加引号，如 `("short video" OR TikTok) AND (attention OR concentration)`。OpenAlex 要求每个裸词都出现，写成词表会漏掉大量文献。
   - 语言空间：中文提问、没有语言标记、也没有保存的默认 → 只问一句“文献要英文、中文，还是都要？”；英文提问不问。
   - 年份：用户给了范围就照用；说“最新/近年”没给数字 → 问一次（近一年/两年/三年/五年）；什么都没说 → 不加窗口，由检索的近一年层补新文献。
   - 期刊分区词（“中科院一区”“Q1”“顶刊”）是**筛选条件**，不是检索词：先用 `scripts/rank_intent.py` 剥离再检索，检索后用 `scripts/rank_filter.py` 过滤。只说“Q1”没说平台时问一句按 JCR 还是 SJR。
2. **路由补充来源**（`references/source_routing.md`）：医学主题加 PubMed；CS/AI 加 arXiv 近一年层和 OpenReview（带 ICLR/NeurIPS/ICML 录用标签）；中文社科加 NSSD，中文医学加 yiigle；其余只用 OpenAlex。用一句话告诉用户启用了什么。
3. **OpenAlex 主检索**（`references/openalex_helper_cheatsheet.md`）：Standard 及以上用 `openalex_helper double-sort`（被引、近期、相关度三条腿），Quick 用 `search --limit 30 --recent 20`。再用 `count` 记下池子规模；少于 30 篇说明查询太窄，重写查询。
4. **补充来源**：`pubmed_helper enrich`（给已找到的论文补 MeSH）、`arxiv_helper search/freshness`、`openreview_helper`、`nssd_helper`、`yiigle_helper`。失败时输出 `[]` 并在 stderr 说明，继续并告诉用户。
5. **联合去重**：`federated_kg_resolver --input-files raw/*.json --output kg.json`（DOI 规范化、去版本号、同题同年但 DOI 不同的条目分开保留）。
6. **相关度分类**：把 `kg.json` 切成每批 10 篇，按 `references/rcs_rubric.md` 打 0–10 分并写一句理由，再用 `rcs_parser` 合并。**相关度是你的判断，不能用被引次数代替**。批量分类可以交给并行子代理（`references/classifier_subagent_prompt.md`）；没有子代理能力时自己分批做，并说明。
7. **饱和度**：`discovery_curve --kg kg_classified.json --output curve.json`。覆盖率低于 0.6 且预算还有，就做引用追溯再回到步骤 5；高于 0.85 或预算用完就停。`method: prior` 表示没有可测量的依据，不是测量值，引用这个数字时必须这么说（`references/stop_decision.md`）。
8. **富集**（可选）：`ss_helper --mode enrich --min-rcs 6` 补高影响力引用数和摘要；`crossref_helper` 只在涉及资助、许可证、临床试验号时用。
9. **期刊分区**（可选，默认关）：`journal_rank fetch` 一次性从公开镜像取数据，数据不随技能分发。中科院“区”和 SJR 四分位是分区，只有 JCR 的 IF 才叫影响因子（`references/journal_metrics.md`）。
10. **输出**：写 300 字左右的概述（共识、方法框架、分歧、最有影响的 3–5 篇，用自己的话写），再用 `data_materialization` 物化数据、`md_report` 生成 Markdown 报告、`generate_exports` 导出 BibTeX/RIS/CSV、`prisma_s_logger` 写 PRISMA-S 日志（`references/output_files.md`）。本技能不带 HTML 渲染器。

**检索式导出**（可选；Audit 默认做，其余按需）：`scripts/search_export/generate.py` 把你重建的概念块装配成各数据库可粘贴的检索式并校验 MeSH 词；Emtree/CINAHL/APA/CMeSH 词表标为“待人工核对”，被 linter 拒绝的检索式不输出。质量说法限定为“专业初稿 + 标注复核点”（`references/search_export/methodology.md`）。

## 模式 B：可审计文献池

适合多条查询、要留痕的场景（5–25 条查询）。

为 `research-idea` 定位时，把跨分支查询与种子追踪分开留痕。先核实 DOI 或 OpenAlex ID，默认最多三篇种子。用 `python -m scripts.openalex_helper --json-envelope citation-network W123 --refs-limit 30 --cited-by-limit 50` 逐篇向前、向后追踪一层。保留原始信封，交给选题工作目录。meta.coverage 分别记录 references 与 cited_by 的总数、返回数、限额和异常。failed、partial、skipped 或达到限额时不能推断文献不存在。聚合去重时只把 data 中的两组记录传给原合并流程。近邻核验使用下方文献池的 record_id 和 query_matches。单次定向补证可额外指定 `--min-queries 1 --max-queries 3`，另存新目录。

```bash
python scripts/pool/search_runner.py run --topic "<主题>" --query-file queries.json --output-dir bundle/
python scripts/pool/search_runner.py validate --bundle bundle/
python scripts/pool_table.py bundle/ --out-dir pool/ [--min-year 2022] [--verification-log verification_log.jsonl]
```

- `queries.json` 是 `{"queries": [...]}`，字符串或对象数组都行；少于 5 条或多于 25 条会拒绝运行。
- bundle 里 `candidates_deduped.jsonl` 是去重后的候选池，`provenance.jsonl` 记录哪个来源、哪条查询、第几名找到它，`manifest.json` 含查询哈希和每次尝试。`status: partial_success` 是正常的（宿主工具 `mcp`/`duckduckgo` 在纯 Python 下记为 skipped）。
- `pool_table.py` 输出 `literature_pool.csv/md` 和 `papers.json`。列：`pool_id, title, authors, year, venue, doi, arxiv, sources, queries, retrieved, verification_status, paper_id`。**没有验证日志时 `verification_status` 一律是 `unchecked`**，它表示“从 API 取回，身份未交叉核对”，不是“已验证”。
- 摘要补全：选文后再 `search_runner.py enrich-abstracts`，不要对全池补。
- 契约和字段：`references/pool-bundle-schema.md`、`pool-paper-schema.md`、`pool-provider-guide.md`。

## 模式 C：观点支撑

输入是一段话或一个论断，输出是能支撑它的真实文献，**不改任何文档**。

1. 向用户确认：篇数（通常 5–15）、年份范围（默认近 5 年）、是否含预印本（默认不含）、引用格式、必引论文（必须由用户给 DOI 或完整元数据，不替用户编一篇凑数）、期刊/机构偏好。把参数复述一遍，得到“开始”再检索。
2. `python scripts/cite/search_papers.py "<论断关键词>" --from-year 2021 --limit 15 --json --log evidence_log.jsonl`：并行查 Semantic Scholar / OpenAlex / Crossref，合并去重，每条结果落盘到 `evidence_log.jsonl`。
3. `python scripts/cite/verify_paper.py batch candidates.json --log verification_log.jsonl`：三级验证。`VERIFIED`：DOI 解析且 Crossref 元数据匹配（标题相似度达标、首作者一致、年份差不超过 1，因为在线首发和卷期日期常差一年）。`LIKELY_REAL`：没有 DOI 或 DOI 失败，但 Semantic Scholar 与 OpenAlex 都找到同一篇。其余 `UNVERIFIED`：丢弃。
4. 向用户展示候选（标题、作者、年份、venue、被引、验证状态、依据摘要的一句话说明它如何支撑该论断），由用户确认或要求替换。`LIKELY_REAL` 必须明确标注。
5. 格式化：`python scripts/cite/format_citation.py --style ieee|apa7|nature|vancouver|gb-t-7714|bibtex --input final_papers.json`。

“支撑”只表示主题和摘要相关。论断是否被全文支持要读全文：用 `integrity-audit`。

## 模式 D：引用插入（门控）

只在用户给了 `.docx`/`.tex` 且明确要插入时用。

1. 先做模式 C 的步骤 1–4，目标章节、篇数、格式和排除章节由用户定；插入前先分析论文结构与已有引用。
2. 插入：`python scripts/cite/insert_citations_latex.py paper.tex final_papers.json --style ieee [--bibtex]`，或 `python scripts/cite/insert_citations_docx.py paper.docx final_papers.json --style ieee`。只在选定章节的句末、句号之前加标记；不改原有文字、图表、公式；编号按首次出现顺序，已有引用从最大号加一继续。
3. **门控（阻塞）**：把最终采用的文献写入 `final_papers.json`，运行
   ```bash
   python scripts/cite/audit_no_hallucination.py final_papers.json --log verification_log.jsonl --report audit_report.json
   ```
   退出码 0 才可交付；2 表示有条目未通过（验证日志里没有它、日志裁决不合格、实时复验不通过、或日志与实时结果不一致），中断，把失败条目逐条报告给用户，由用户选择丢弃、替换（回到检索）或放弃；3 是运行错误，修复后重跑。不得跳过审计、伪造审计报告，或把 FAIL 当 PASS。
4. 交付后再检查：编号连续、正文引用与列表一一对应、格式统一、原文未被修改（做 diff）、没有用户排除的预印本。`LIKELY_REAL` 的文献在报告中单独标出。

四个证据链文件保留到交付完成：`evidence_log.jsonl`（检索脚本产生）、`verification_log.jsonl`（验证脚本产生）、`final_papers.json`、`audit_report.json`。前两个只能由脚本产生，不能手写。引用格式规范见 `references/cite-citation-formats.md`，API 说明见 `references/cite-api-reference.md`，边界情况见 `references/cite-workflow-edge-cases.md`。

## Output

- 模式 A：文献清单（含 RCS 分和理由）、覆盖率及其方法、概述、导出文件；
- 模式 B：`bundle/` 与 `pool/`；
- 模式 C：带验证状态的候选列表和格式化引用；
- 模式 D：改动后的稿件、`audit_report.json` 和一份引用报告（添加数量、审计结论、各条验证状态与来源、各章节分布）。

每次都写明：用了哪些来源、哪些被限流或失败、哪些步骤跳过了。

## Boundaries

- 不编造、不凭记忆补全任何文献信息；缺字段就留空并标注。
- 验证只能证明“这篇文献存在且元数据对得上”，不能证明它支持论断。
- 分区、覆盖率、相关度都是启发式或第三方数据，按来源标注，不当作权威结论。
- 不抓取需要登录或验证码墙后面的内容；检索式导出对订阅库只给可粘贴的字符串，不尝试绕过。
- 检索无结果或来源受限时如实报告，不用编造补上。
- 作者决定引用什么；本技能只提供候选和证据。
