# docs

整套 skill 的文档，不是 skill 本身。项目介绍在根目录 [README.md](../README.md)。

| 位置 | 内容 |
|---|---|
| `USER_GUIDE.md` | 使用手册，也是 Cloudflare 站点手册的内容源 |
| [RESEARCH_WORKFLOW_REQUIREMENTS.md](RESEARCH_WORKFLOW_REQUIREMENTS.md) | 科研工作流需求、基线审查与确定的产品选项 |
| [无人值守审阅](AUTONOMOUS_RESEARCH_AUDIT.md) · [实施计划](AUTONOMOUS_RESEARCH_PLAN.md) · [问题跟踪与验收](AUTONOMOUS_RESEARCH_TRACKING.md) | 服务器能力、交付标准、回归结果及实机放行条件 |
| [连续科研演练](walkthrough/CONTINUOUS_RESEARCH.md) | 人工与自动模式、补证、跨会话恢复、离线验收和真实后端边界 |
| `NATURE_INTEGRATION.md` | 逐项记录 nature-skills 的能力对应、移植取舍及依赖 |
| `REVIEW.md` | 仓库审查发现、修复与核验范围 |
| `walkthrough/` | 用真实脚本跑通的合同 → 实验计划 → 论断账本 → 写作门控 → 稿件核对演练，夹具全是合成数据。重新生成：`python docs/walkthrough/run_walkthrough.py` |
| `handbook/zh/` | 上游科研手册（中文，含 `博士生科研入门辅导.pdf`），Supervisor-Skills 的拷贝 |
| `handbook/en/` | 上述手册的英文镜像 |
| `handbook/assets/` | 手册里用到的插图（手册内用 `../../assets/` 引用，不要改动相对位置） |
| `SLIMMING.md` | 67 → 49 个 skill 的合并与删除记录，旧 skill 名到新位置的对照 |
| `UPSTREAM.md` | Supervisor-Skills 的同步策略与本地改动清单 |
| `SELFUSE.md` | 仅自用的边界，以及一旦分享要先处理什么 |

## 目录改名对照（2026-11-23）

| 旧位置 | 新位置 |
|---|---|
| `heji/0_主轴/unified-router-skills/` | `router/` |
| `heji/0_主轴/contracts/` | `contracts/` |
| `heji/0_主轴/docs/` | `docs/` |
| `heji/1_期刊会议论文写作/unified-paper-skills/` | `paper/` |
| `heji/2_学位论文写作/unified-thesis-skills/` | `thesis/` |
| `heji/3_科研过程/unified-research-skills/` | `research/` |
| `heji/4_论文汇报展示/unified-presentation-skills/` | `presentation/` |
| `paper/handbook/` | `docs/handbook/zh/` |
| `paper/handbook-en/` | `docs/handbook/en/` |
| `paper/assets/` | `docs/handbook/assets/` |
| `heji/README.md` | 并入根 `README.md` |

## 移出仓库的东西

下列内容不属于项目本身，已移到仓库外的 `../<仓库目录名>-extras/`（与本仓库同级的目录，例如仓库目录叫 `researchbox` 就是 `../researchbox-extras/`），需要时放回即可：

| 东西 | 去向与原因 |
|---|---|
| `heji/Supervisor-Skills/` | 上游 HKUSTDial 仓库的完整克隆（含自带 `.git`，约 116 MB），一直不入库，只用于对比。现在对比脚本通过 `--upstream` 或环境变量 `SUPERVISOR_SKILLS_DIR` 指定位置 |
| `heji/0_主轴/docs/archive/实验组合推荐.md` | 整合前的旧说明，内容早已并入 `research/skills/experiment-pipeline/references/combos.md`，仅留档 |
| `__pycache__/`、`.pytest_cache/` | 运行缓存，已清理，会按需重新生成 |

`PROVENANCE.md` 里出现的 `3_科研过程/...`、`4_论文汇报展示/...` 等路径，是**当年来源合集里的位置**（记录某个 skill 取自哪里），不是现在的目录，按历史记录保留。
