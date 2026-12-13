# 科研工作流操作指南

单独使用技能时不要求建课题。下文从已安装的 experiment-pipeline 目录运行 `python scripts/workflow.py 命令 --project 课题根目录`，带数据的命令从标准输入读取 JSON。

- `mode` 输入 `{"mode":"manual"}`、`{"mode":"default"}` 或 `{"mode":"auto"}`。允许附 `human_gates`。保留未决问题、余额及历史，转人工时暂停，切回自动后须明确 `resume`。
- `task` 传 `{"kind":"read","skill":"result-audit","files":["results/audit.md"]}`，按返回的技能指南只读副本并把结果保存到独立 output。进度查询直接用 `status`。
- 修改前 `task` 传 `{"kind":"code","skill":"experiment-run"}`。也支持 protocol、result、draft、batch。按返回的 takeover 执行该技能，先对账已启动作业，停止派发其余项。只在明确恢复后 `resume`。补实验仍需通过受管批次审批，禁止直接运行训练脚本。
- 原有状态可直接读取。`upgrade` 为旧状态创建升级前副本，再登记新版控制字段。
- 仓库安装器 `--verify` 只读检查指定包的模块、技能、模板及运行入口，按包报告版本摘要。升级先在新目录试装。

`reconcile` 仅对账，保留人工暂停。用 `status` 的 `delivery_type`、`target_met`、`termination_reason`、`remaining_work`、`quality_status` 和实际文件判定目标。普通 `change` 不可增加限额。操作者明确追加额度时，先暂停并结算活动批次，再调用 `authorize`，输入完整 limits、reason 及可选完整 scope。监督程序不得把模型建议转成操作者指令。
