# CLAIM_LEDGER: 论断账本与交接

论断账本是 E 链交给写作链的**唯一证据交接物**。本文件不新造一份 schema，而是规定三份已有账本如何对接。

## 三份账本，三个粒度

| 账本 | 一行是什么 | 编号 | 谁写 | 真相源 |
|---|---|---|---|---|
| **论断账本** | 一条**研究论断** | `C1`、`C2` | E 链 `result-to-claim` | `result-to-claim/assets/claim-ledger.template.csv`，校验 `scripts/claim_ledger.py` |
| **稿件论断账本** | 稿件里的一个**论断句子** | `C001`、`C002`（工具自动补零） | 写作链回查 `integrity-audit` | `integrity-audit/scripts/integrity_tools.py` |
| **concern ledger** | 审稿人的一条**意见** | `R1-M1`、`R1-m1` | `review-simulator`、`rebuttal-writer` | `review-simulator/references/concern-ledger.md` |

三者不合并。合并会丢信息：一条研究论断可以对应稿件里多处句子，一条审稿意见可以针对论断、也可以针对写作。

## 链接表：句子指向论断

稿件论断账本与论断账本之间，用一张独立的链接表连接：

```
ms_claim_id,claim_ref
C003,C1
C007,C1
C012,C2
```

- `ms_claim_id`：稿件论断账本里的 `claim_id`（`C003` 这种）。
- `claim_ref`：论断账本里的 `claim_id`（`C1` 这种）。
- 一个 `ms_claim_id` 只能出现一次；多个句子可以指向同一个 `claim_ref`。
- 链接表放在稿件所在项目里，随稿件版本更新。

## 证据上限规则

稿件句子的判定不得**高于**它所指向研究论断的判定。判定取值与顺序：

| 论断账本 `verdict` | 稿件句子允许的最高 `verdict` |
|---|---|
| `yes`（非代理评测） | `supported` |
| `partial` 或代理评测的 `yes` | `partial`，必须有 `revision` |
| `no`、`REVIEW_UNAVAILABLE`、空 | `unsupported` 或 `cannot-check` |

`not-a-claim` 与 `cannot-check` 不算越过上限。完整性检查须为 `pass`，或在 `warn` 时将影响及解决依据写入该行 `reason`。完整性为 `fail`、`unavailable`、缺失或置信度为 `low` 时，禁止作为成立的论断写入稿件。保留原始失败和缺失记录。

`gate` 和 `check-links` 共享同一静态上限。JSON 输出以 `scope=static` 标明检查范围。缺失或非法置信度也会阻止放行。限缩措辞不得重复原论断。在受管课题中，还要经过正式指标复算、批次覆盖和变更核验。受管结果以 `evidence_scope.scope=managed` 标记。只在 `workflow.py check` 通过写作检查后使用当前 `writable` 范围。单独通过 CSV 格式检查不能授权写作。

## 脚本能检查什么、不能检查什么

`contracts/ledger_map.py` 只检查**记账是否一致**：

- `claims`：从合同读出论断表，校验编号与必填字段，输出 `experiment-plan` 可用的 `claims` 数组。
- `gate`：对合同里每条论断，对照论断账本，报告静态上限：`open`（`yes`）、`restricted`（`partial` 或代理评测，只能用账本 `revision` 栏的更窄说法）、`blocked`（`no`、判定不可用、完整性失败）、`untested`（账本里没有这一行）。
- `check-links`：核对链接表、稿件论断账本、论断账本三者：链接指向存在的行、本应链接的句子没落空、稿件判定没有越过上限。
- `impact C2 MS.csv LINKS.csv --visual-links VISUALS.csv`：列出更正涉及的稿件句子和图表或幻灯片位置。可选的视觉来源表用 `claim_ref,artifact,location` 三列，每个关联一行。把待核的无来源陈述列在同表，`claim_ref` 留空。命令根据已有链接定位，未录入的材料需要人工阅查。

它**不能**判断一句话的措辞是否真的比证据强，也不能判断证据是否真的支持论断。这两件事分别留给 `integrity-audit`（句子对证据）和 `result-to-claim`（证据对论断）。

它也**看不到没进账本的句子**。稿件论断账本由 `integrity-audit extract` 按词法抽取（有数字、因果词、强度词或引用的句子），一句只写“更快”“更好”而没有数字和强度词的话不会被抽到，除非作者或审阅者手工补一行。`check-links` 只检查账本里已有的行，所以漏抽的句子不会被它拦下。演练见 `docs/walkthrough/WALKTHROUGH.md` 第 4 节。

## 流程

1. 合同写好 → `ledger_map.py claims` 抽出论断，交给 `experiment-plan`。
2. E 链跑完 → `result-audit` → `result-to-claim` 填论断账本，`claim_ledger.py validate` 通过。
3. 写作前 → `ledger_map.py gate`：`blocked` 与 `untested` 的论断不进入正文的结果部分；`restricted` 只用账本的 `revision` 说法。
4. 稿件成形 → `integrity-audit extract` 得到稿件论断账本，作者填链接表，`integrity-audit` 逐句判定。
5. 回查 → `ledger_map.py check-links`。出现 `ERROR`（越过上限、链接落空）则退回写作或 E 链，不放行。
6. 写作链与审稿链**只读**论断账本。判定变了，回 E 链重跑并更新账本。

## 与 concern ledger 的关系

审稿意见如果质疑某条研究论断，作者回应前先回到论断账本看这一条的判定与缺口。`rebuttal-writer` 不得写出强于账本的话（"we show…"对应 `partial` 的论断就越线），这一条由 `FIDELITY.md` 的证据上限规则约束，目前没有脚本检查，靠 `rebuttal-writer` 自己的门控和作者把关。
