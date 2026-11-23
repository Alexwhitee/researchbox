# 两套组合与共用纪律

## 目录

1. 组合 A：本地无 GPU
2. 组合 B：服务器 GPU
3. 共用纪律
4. 说明

## 1. 组合 A：本地无 GPU

顺序：`experiment-plan`（拆 claim、写实验卡，区分 P0 骨干实验与 backlog）→ `research-explore`（小子集试错，需授权）→ `setting-up-reproducible-analysis` → `experiment-run`（只按已批准的卡执行，保存日志、指标、运行清单）→ `result-audit`、`investigating-anomalous-results` → `result-audit` → `result-to-claim`（含补消融）→ `venue-evidence-audit`。

本地场景不需要 SSH 或 GPU 调度，`experiment-queue` 可跳过。跨模型评审若不可用，按各 skill 的说明改为自查并披露。

## 2. 组合 B：服务器 GPU

顺序：`experiment-plan` → `experiment-run`（部署与首批结果；训练模式：保守启动、启动验证、短跑、完整训练，可恢复）→ `experiment-queue`（多 seed、网格，OOM 重试，监控）→ `investigating-anomalous-results`（不收敛、复现失败）→ `result-audit` → `result-to-claim` → `stats-audit`（统计报告）→ `paper-reproduction`（复现基线，按需）。

`experiment-queue` 依赖免密 SSH 和服务器上的会话管理工具，使用前先配置好；多配置、多 seed 的长任务交给它统一调度，不要手动逐个启动。

## 3. 共用纪律

1. 先规划，后运行：每张实验卡写清完成、拒绝、停止条件，批准后才执行。
2. 声称前必须重跑：不根据中间日志写结论，重新运行并读原始输出。
3. 异常先查原因：先排查数据、代码、环境，再调参。
4. 结论分级：`result-to-claim` 判断结果能支持什么、不能支持什么，缺什么证据补什么。
5. 记录可复现信息：命令、commit、seed、配置、环境。

## 4. 说明

组合来自作者整理的《实验组合推荐》。该推荐依据阅读各 skill 的说明写成，当时没有实际运行这些 skill；第一次使用前，先用一个小实验试跑。
