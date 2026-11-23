# research 包：E 实验证据链

科研过程的一整套 skill：文献、精读、引用核查、实验规划与执行、结果审计与结论判断。面向 Claude Code 和 Codex。实验部分从 `experiment-pipeline` 进入。
姊妹项目：`paper`（论文写作）、`thesis`（学位论文）、`presentation`（图表与汇报）；本项目按名称路由到它们，名单见 `external_skills.txt`。

## Skills

## 0. Workflow and routing

| Skill | What it does |
|---|---|
| [`experiment-pipeline`](skills/experiment-pipeline/SKILL.md) | Routes the experiment part of a thesis or paper through its lifecycle, for a local no-GPU setup or a server GPU setup, by naming the one... |

## 1. Idea and question

| Skill | What it does |
|---|---|
| [`research-idea`](skills/research-idea/SKILL.md) | Turns the user's materials (project background, results, a draft, a repo, or a vague lead) into a literature-grounded scientific question... |

## 2. Literature search and review

| Skill | What it does |
|---|---|
| [`literature-review-zh`](skills/literature-review-zh/SKILL.md) | Writes a Chinese literature review or related-work section from an audited candidate pool, scoring papers for relevance, planning 3 to 7... |
| [`literature-search`](skills/literature-search/SKILL.md) | Use when the user wants to find academic papers, build an auditable literature pool, find references that support a claim, or insert... |

## 3. Reading

| Skill | What it does |
|---|---|
| [`paper-deep-reader`](skills/paper-deep-reader/SKILL.md) | Produces a source-traceable, figure-interleaved close-reading report for ONE academic paper in Chinese or English, readable from zero... |

## 4. Citation check

| Skill | What it does |
|---|---|
| [`citation-checker`](skills/citation-checker/SKILL.md) | Checks the citations of a paper straight from its LaTeX source or PDF, without needing a clean . |

## 5. Experiment planning

| Skill | What it does |
|---|---|
| [`experiment-plan`](skills/experiment-plan/SKILL.md) | Turns a stable research idea or method into a claim-driven experiment plan: frozen claims and anti-claims, experiment cards that predeclare... |

## 6. Running and reproduction

| Skill | What it does |
|---|---|
| [`experiment-queue`](skills/experiment-queue/SKILL.md) | Runs and monitors large experiment batches (10+ jobs, multi-seed or multi-config grids, teacher-then-student phases) on a GPU host over SSH... |
| [`experiment-run`](skills/experiment-run/SKILL.md) | Implements and executes approved experiment cards or plan items, locally or on one GPU host, with a sanity run first, a bounded debug... |
| [`paper-reproduction`](skills/paper-reproduction/SKILL.md) | README-first reproduction of deep learning paper repositories: scan the repo, pick the smallest documented inference or evaluation target... |
| [`paper-reproduction`](skills/paper-reproduction/SKILL.md) | Read-only analysis of a deep learning research repository: map model structure, training and inference entrypoints, configs and likely... |
| [`research-explore`](skills/research-explore/SKILL.md) | Explicitly authorized, candidate-only exploration on top of a durable current_research anchor: frozen campaign (task, dataset, benchmark... |
| [`safe-debug`](skills/safe-debug/SKILL.md) | Conservative diagnosis of deep learning research failures before any patching: given a traceback, CUDA OOM, checkpoint load failure, shape... |
| [`experiment-run`](skills/experiment-run/SKILL.md) | Conservative execution of a selected training command with bounded evidence: startup verification, short-run verification, full kickoff or... |

## 7. Result audit and claims

| Skill | What it does |
|---|---|
| [`investigating-anomalous-results`](skills/investigating-anomalous-results/SKILL.md) | Root-cause discipline for results that are surprising, impossible, too good, contradict a sanity check, fail to replicate, or a pipeline... |
| [`result-audit`](skills/result-audit/SKILL.md) | Audits finished experiment results before any claim is written: checks ground-truth provenance, score normalization, phantom or untraceable... |
| [`result-to-claim`](skills/result-to-claim/SKILL.md) | Decides what a finished set of experiments actually supports: for each intended claim it records yes, partial or no with an evidence... |
| [`setting-up-reproducible-analysis`](skills/setting-up-reproducible-analysis/SKILL.md) | Sets up an isolated, reproducible workspace before analysis or experiments run: detect or create an isolated worktree, pin the environment... |
| [`venue-evidence-audit`](skills/venue-evidence-audit/SKILL.md) | Audits what experimental evidence a target venue expects by reading five to ten recent, highly relevant papers from it, then compares their... |
| [`result-audit`](skills/result-audit/SKILL.md) | Gate that stops any result, effect, significance or reproducibility claim until the analysis has been run fresh from raw data and its... |

## 目录

```
skills/<name>/   SKILL.md, PROVENANCE.md, agents/openai.yaml, references/, scripts/, tests/
scripts/         lint_skills.py, lint_project.py, check_shared_sync.py, build_meta.py, add_toc.py
AUTHORING.md     规范（含科研过程的保真规则）
stages.json      阶段名单，供 INDEX 生成
```

## 维护

```
pip install -r requirements-lint.txt
python scripts/build_meta.py && python scripts/lint_skills.py && python scripts/lint_project.py && python scripts/check_shared_sync.py
```

## 需要知道的限制

- **没有 GPU、SSH、conda 环境**：`experiment-queue` 只在假主机和 dry-run 下测过（`screen`、`nvidia-smi`、真实 SSH 都没跑）；`experiment-run`、`paper-reproduction`、`research-explore` 没跑过真实训练、检查点下载或变体执行。
- **`experiment-queue` 的一个已知行为**：沿用源码，某个阶段 `stuck` 后，依赖它的后续阶段仍会启动，SKILL.md 有警告。批量实验里这可能浪费算力。
- **`literature-search`**：多数据源只实测了 OpenAlex、Crossref、arXiv；Semantic Scholar、PubMed、OpenReview、NSSD、yiigle 未实测。`insert_citations_docx.py`、`insert_citations_latex.py` 只验证了 `--help`，没有在样例上插入过，它们会改动稿件，先备份再用。
- **`literature-review-zh`、`paper-deep-reader`**：没装 TeX、pandoc，LaTeX 编译和 Word 导出没验证；完整语义对齐需要 agent 逐条判断，没跑过。
- **`citation-checker`**：没在真实 PDF 上验证；Semantic Scholar 匿名限流较严，长列表可能出现 `check_failed`。
- **跨模型评审（原先依赖 Codex MCP）** 现在是可选步骤；没有时用新一轮自查，并必须披露为自查。
- 《实验组合推荐》依据阅读写成，没有实际运行过；第一次使用前先用小实验试跑。
- 用不到的 `scholaraio` 已移出本仓库（原先放在仓库外的 `buyong` 目录）。
