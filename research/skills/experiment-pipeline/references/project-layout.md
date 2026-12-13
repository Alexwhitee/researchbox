# 科研课题目录与命名

从 `experiment-pipeline` 技能目录执行。新课题先初始化布局，再用连续科研流程登记目标和授权。

```sh
python scripts/workflow.py layout-init --project /path/to/project
python scripts/workflow.py layout-check --project /path/to/project
```

首次初始化可使用尚未创建的目录、空目录或仅有 `.git/` 的目录。重复初始化根据现有清单补齐目录和模板文件。同名文件保留原内容，内容有差异时列入 `hints`，类型或路径冲突列入 `errors`。启用 idea worktree 前，先提交项目基线。

## 默认位置

| 路径 | 内容 |
| --- | --- |
| `src/`、`configs/`、`scripts/` | 代码、实验配置、预处理与启动脚本。启用 idea 隔离后，在登记的 worktree 内修改候选代码和配置。 |
| `data/raw/`、`data/processed/`、`data/splits/` | 原始数据、处理后数据和划分。预处理读取原始数据，派生文件写到处理后数据目录。数据说明记录输入、版本、校验和与处理命令。 |
| `literature/` | 文献索引、笔记和 BibTeX 库，可选的 `pdfs/`。Zotero 等外部库通过 DOI、arXiv ID 或链接引用。受管的本地文献文件仍需通过相对路径校验。 |
| `ideas/`、`experiments/` | 选题报告与选题状态、实验卡和资源清单。选题状态文件名固定为 `idea-state.json`。 |
| `eval/` | 跨 idea 共用的评测脚本、指标配置与基线。固定评测从课题根目录读取和冻结，候选实现从 idea worktree 读取和冻结。 |
| `runs/`、`results/`、`outputs/` | 原始运行与批次记录、审计与论断账本、工具生成的报告与导出物。 |
| `paper/` | 论文合同、正文、附录和投稿实际引用的图表。引用记录将论断与图表关联到账本或正式运行。 |

工具使用固定路径管理 `runs/`、`.researchbox/`、`PIPELINE.md` 和 `outputs/experiment-pipeline/` 下的交接文件。验证与测试在各自批次登记真实的 `data` 和 `split`，正式批次沿用独立性检查。为新目录和文档使用小写英文 kebab-case，例如 `error-analysis.md`。Python 模块沿用所在包的 snake_case。新增划分可以命名为 `validation` 和 `test`，数据版本写在登记记录中。

## 接入现有课题

直接运行 `layout-check`。它只读课题目录，输出 `paths`、新产物建议路径 `artifacts`、`errors` 和 `hints`。错误返回退出码 `2`，只有提示时返回 `0`。选题阶段允许实验卡、正式结果和论文均缺失。检查会提示常见旧位置，例如 `docs/ideas/idea-state.json` 和根目录的 `PAPER_CONTRACT.md`，由宿主或作者核对后人工登记。

在课题根目录手工创建 `project-layout.json`。清单中的角色值是课题相对目录，未填写的角色使用模板默认值。代码、配置与脚本可沿用上游工程的嵌套结构。各角色分别登记，原始数据、处理后数据与划分使用独立目录。保留路径不可用作自定义目录。

```json
{
  "schema_version": 1,
  "paths": {
    "src": "upstream",
    "configs": "upstream/settings",
    "ideas": "docs/ideas",
    "data_raw": "datasets/original",
    "data_processed": "datasets/prepared",
    "data_splits": "datasets/holdouts",
    "paper": "University Thesis"
  }
}
```

继续使用学校模板、上游代码、原始数据和文献库的文件名。比如在登记了 `University Thesis` 后，仍可在写作交接事件显式传入 `"draft":"University Thesis/main.tex"`。布局检查的命名提示适用于后续新建资料。

新产物路径优先采用事件中的显式路径。省略字段时沿用已登记的对应路径，其次从布局清单和模板默认值计算。宿主可以从 `layout-check.artifacts` 取得调查报告、选题报告、论文合同、计划、资源清单、固定基线、审计、论断账本及草稿的建议位置，再交给各技能创建或读取。批次继续显式登记数据、源文件和命令。调整清单不会迁移旧材料，也不会修改授权、固定评测版本或论文证据。

## Git 与备份

默认提交代码、配置、实验计划、数据说明、文献索引与论文源文件。模板忽略原始数据、下载的 PDF、运行与报告目录、工作流状态和常见缓存。修改布局后按需调整 `.gitignore`。按课题的备份安排保留决策流水和工作流状态，以及审计所需的运行清单、指标、检查点和数据版本。审计表与论文证据引用应保留 `runs/` 相对路径，恢复时保留这些路径及文件内容。
