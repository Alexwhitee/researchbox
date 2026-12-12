# 恢复、变更与预算

- 先 `status`，要继续才 `resume`。只读进展不派发。再次 `dispatch` 同一批次前核对状态，已经运行的只接续监控。`pending_decision` 不变时复用原问题。计划、选题、账本和实际运行各以原文件为准，`.researchbox/workflow.json` 管理决定和预留。损坏、未知版本、课题移动或状态不明时停止新增提交，核实原始文件、进程和队列后从已核验材料恢复。新课题不继承授权。
- `pause` 暂停后续提交。`stop` 撤回后续任务，只有明确要求取消受管作业时才带 `--cancel`。不清理原始结果。`report` 输出当前交接记录。退出宿主后没有新服务接管跨阶段任务。
- `limits` 用 `wall_seconds`、`gpu_seconds`、`api_cost`。时间按每项任务上限累计预留，失败计实际消耗，状态未知保留预留。付费后端缺可靠计量时不派发。`scope.gpus` 为整数设备列表，`host` 为实际目标主机名，`conda` 为已有环境名，`concurrency` 为最大并发。目标主机已获批准时，在该 Linux 主机的课题目录运行安装好的技能，设置批次 `gpu:true`，在宿主已有的持久终端执行派发。只维护一份权威课题状态，不复制活跃状态到多个目录。不得自行新建 SSH 连接、传出数据或租用算力。真实 GPU 和远程环境须另行实测。
- `record` 输入 `{"event":"change","kind":"result","claims":["C1"],"reason":"复算发现错误"}`。`presentation` 仅记标题或排版更正。`direction` 回候选，`hypothesis` 重新查新，`resources` 复核资源和受影响的选题记录（用 `resources` 字段给新描述，可更新 `scope` 和 `limits`），`protocol` 重做设计，`code` 重做试跑，`batch` 重拟批次，`result` 重审结果。`mode` 只改变之后的节点。影响试跑的资源变化加 `invalidate_trial:true`。更正保留旧账本、原始输出和更正依据，使用合同工具 `impact` 定位已有稿件和图表，禁止直接覆盖已冻结数据。
- 单独调低预算用 `change` 的 `kind:"budget"` 和完整 `limits`。新的上限须包含已用额度。未运行且超额的批准撤回，已有证据可以正常审计。
- 有硬截止时间时用 `scope.deadline_epoch` 传整数 Unix 秒。按照任务时限之和保守核对剩余时间，启动时再核对一次。预览、派发和恢复使用同一 Python 解释器和版本。GPU 主机先激活已授权的 conda 环境再生成批次。
- `safe-debug` 先定位原因。授权 `scope.repair:true` 时，失败任务在修改前 `record` 提交 `{"event":"repair","issue":"同一故障使用相同描述","cause":"implementation","action":"patch","reason":"诊断和预期修复"}`，再检查 `repair` 动作。同一问题最多 2 次补丁，此后仅本轮生成代码能用 `action:"rebuild",generated_only:true` 重建，最多 2 次。环境错误不通过重写模型修复。每次实际重试使用新批次编号，重新核对预算和所需的检查。不可重复提交尚未对账的任务。
- 管理入口只执行冻结的 Python 脚本。代码和数据必须由宿主在使用前检查，禁止把密钥写入源码、命令、日志或控制记录。应用层校验无法隔离任意外部程序，访问控制和网络限制由宿主与运行环境实施。
