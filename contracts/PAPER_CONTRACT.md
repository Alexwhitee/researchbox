# PAPER_CONTRACT: 论文合同

合同是三条链的共同起点：一份把"这篇论文要证明什么"写死的文档。它的核心是 **待证论断清单 C1..Cn**。E 链据此规划实验，P 链和 T 链据此决定正文能写什么。

## 谁填、谁读

| 链 | 动作 |
|---|---|
| P 英文论文 | 用 `tech-paper-template`（技术论文或基准论文两种模式）填写下面的思考模板，贡献一栏落成论断表 |
| T 中文学位论文 | 以章节规划填写，章节的创新点落成论断表；`where` 列写章节 |
| E 实验证据 | `experiment-plan` 读论断表作为 `claims`；`result-to-claim` 对每个 `C<n>` 给出判定 |

## 编号规则

- 新调查的方向编号用 `I1`、`I2`。旧选题报告的 `C1` 也只表示候选。作者选定方向后在规划笔记记录来源，再按待证论断独立分配合同编号。一个选题可产生多行论断。沿用已有合同编号，不能直接复制候选编号。
- 接收完整调查时核对报告与运行记录，只有 `recommended` 且 `claim_eligible: true` 可正式移交。最强替代解释填入 `anti_claim`，正式验证所需的对照、指标和证据边界填入 `minimum_convincing_evidence`。探索观察保留初步性质。

- 研究论断编号为 `C<n>`（`C1`、`C2`，不补零）。这与 `experiment-plan` 的 `claims[].id` / `cards[].claim_id` 以及 `result-to-claim` 账本的 `claim_id` 已经一致，沿用即可。
- **不要和稿件句子编号混淆**：`integrity-audit extract` 给稿件句子自动编 `C001`、`C002`（补零三位）。那是另一个编号空间。链接表里两者分别叫 `claim_ref`（研究论断）和 `ms_claim_id`（稿件句子），不要在任何新文件里再出现裸的 `claim_id` 同时指两种东西。

## 模板

### 论文类型
Technique 论文 / New Problem（新设定）论文 / Benchmark 论文：<择一，并写一句理由>

### 思考模板（`tech-paper-template` 的格子，各一到四句）

| 格子 | 内容 |
|---|---|
| 研究背景 | |
| 局限 1 | 先前工作 X 没有处理 Y |
| 局限 2 | |
| 关键想法 / 研究目标 | |
| 挑战 1 | 为什么朴素方案不行 |
| 挑战 2 | |
| 方法模块 | 每个模块对应哪个挑战 |

### Claims

每个贡献落成一行。表头固定，`ledger_map.py claims` 按这张表读取。

| id | statement | primary | minimum_convincing_evidence | anti_claim | where |
|---|---|---|---|---|---|
| C1 | <可证伪的论断> | true | <强审稿人会接受的证据> | <必须排除的替代解释> | <章节> |

字段含义（与 `experiment-plan/assets/experiment-cards.template.json` 的 `claims[]` 对齐）：

- `id`：`C<n>`，唯一。
- `statement`：可证伪、带范围的一句话。没有范围词就写成它能被检验的最窄形式。
- `primary`：是否主论断。建议不超过两条（与 `validate_cards.py` 的告警一致）。
- `minimum_convincing_evidence`：必填。没有它，这条论断无法规划实验。
- `anti_claim`：必须排除的替代解释，例如"收益只来自参数更多"。
- `where`：（可选）这条论断在稿件里被论证的章节。写作链和回查用。

### 一致性自查（`tech-paper-template` 的四点检查）

合同写完后，用 `tech-paper-template` 的一致性检查过一遍：局限是否被挑战对应、挑战是否被模块对应、模块是否被论断对应、论断是否有可能的证据。

## 用法

```
python ledger_map.py claims PAPER_CONTRACT.md -o claims.json   # 抽出 claims 数组，粘进 experiment_cards.json
python ledger_map.py gate PAPER_CONTRACT.md claim-ledger.csv   # 写作前：每条论断此刻能写成什么程度
```
