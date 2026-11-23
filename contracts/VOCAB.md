# VOCAB: 统一词表与对照

现有 skill 各自定义了词表。本文件**登记并对照**它们，并为新写的文档指定一个默认词。**不要求现有 skill 立刻改输出**；改 skill 的输出会连带改它们的脚本和测试，收益小于风险（见"输出目录"一节）。

标注说明：`[脚本强制]` 表示有脚本检查；`[约定]` 表示只是对照约定，没有脚本强制。

## 1. 论断判定

| 用在哪 | 取值 |
|---|---|
| 论断账本（`result-to-claim`）`[脚本强制]` | `yes`、`partial`、`no`、`REVIEW_UNAVAILABLE`；置信度 `high`、`medium`、`low` |
| 稿件论断账本（`integrity-audit`）`[脚本强制]` | `supported`、`partial`、`unsupported`、`cannot-check`、`not-a-claim` |

对照与证据上限见 `CLAIM_LEDGER.md`。`ledger_map.py check-links` 强制这个对照。

## 2. 问题严重度

现有五套，含义并不完全相同，只列已知的对应关系：

| 词表 | 用在哪 | 对应到默认词 `[约定]` |
|---|---|---|
| `P0` / `P1` / `P2` | `stats-audit` 的发现；`experiment-plan` 卡片的优先级 | **默认词**（新文档用它） |
| `CRITICAL` / `MAJOR` / `MINOR` | `pre-submission-reviewer` | P0 / P1 / P2 |
| `major` / `minor`，外加 `blocking` 标记 | `review-simulator` concern ledger | major≈P1、minor≈P2，`blocking`≈P0 |
| `PASS` / `WARN` / `FAIL` | `result-audit` 总判 | FAIL≈P0，WARN≈P1 |
| `ERROR` / `WARNING` / `NEEDS_POLICY` / `NOT_CHECKED` / `PASS` | `venue-compliance` | ERROR≈P0，WARNING≈P1；`NEEDS_POLICY` 与 `NOT_CHECKED` 是"没查"而不是严重度，不要折成 P 级 |
| `P1` / `P2` / `P3` / `SKIP` | `venue-evidence-audit` 的**证据缺口优先级** | 不是问题严重度，是"补不补这个实验"的优先级；不要和上面混用 |

## 3. 引用核验状态

| 词表 | 取值 | 对应到默认词 `[约定]` |
|---|---|---|
| `citation-checker`（**默认词**） | `verified`、`needs_review`、`unverified`、`check_failed` | — |
| `citation-checker` | `verified`、`check`、`fix`、`unverifiable` | `verified`→verified；`check`→needs_review；`fix`→needs_review（作品存在、字段有冲突）或 unverified（找不到这篇）；`unverifiable`→unverified（查过没找到）或 check_failed（没有来源可查） |
| `literature-search` | `VERIFIED`、`LIKELY_REAL`、`UNVERIFIED`；无检索记录为 `unchecked` | VERIFIED→verified；LIKELY_REAL→needs_review；UNVERIFIED→unverified；unchecked→check_failed |

`fix` 与 `unverifiable` 在语义上比默认词多承担一层信息，对照时必须看原报告的原因栏，不能只看状态词。

## 4. 输出目录

各 skill 的输出目录按各自脚本约定，**登记现状，不改名**：

| skill | 输出目录 |
|---|---|
| `experiment-plan` | `experiment-plan/` |
| `paper-reproduction` | `repro_outputs/` |
| `experiment-run` | `train_outputs/` |
| `safe-debug` | `debug_outputs/` |
| `paper-reproduction` | `analysis_outputs/` |
| `research-explore` | `explore_outputs/` |

新写的 skill 默认用 `outputs/<skill-name>/`。已有的六个不为统一而改名：改名要同步改脚本、模板、测试与相互引用，而目录名不一致只影响美观，不影响链间交接（交接物是账本文件，不是目录）。

## 5. 阶段（`metadata.stage`）

各项目的 stage 词表按项目定义，见各自 `scripts/build_meta.py` 与 `stages.json`。跨项目没有统一，也不需要统一：它只驱动各项目自己的 `INDEX.md` 分组。
