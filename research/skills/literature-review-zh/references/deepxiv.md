# 从 DeepXiv 候选到方向综述

适用于本地已有官方 DeepXiv `search --format json` 输出，或增强版 SDK 生成的 `cache/evidence.json`。可以直接用普通检索、提供的 PDF 和本地书目完成同一流程。

## 导入

从本技能目录解析脚本路径，指定一个新的 JSONL 作为输出。

```bash
python scripts/import_deepxiv_evidence.py deepxiv-search.json --output deepxiv-candidates.jsonl
python scripts/import_deepxiv_evidence.py cache/evidence.json --output deepxiv-report-candidates.jsonl
```

- 两类输入分别读取 `result` 和 `references`。脚本只产出未核验的候选，并记录来源文件、原记录位置和可用章节名。
- 增强版缓存可能含章节片段，也含自动识别的指标和数据集。回到原文核验，禁止把两个列表按位置配对或将缓存报告当作一手来源。只有一个种子论文的缓存，只能支撑单篇笔记。
- 将候选与现有文献池去重、评分。继续在已选且已核验的记录上运行 `build_evidence_cards.py`。只有作者能够据原文核验的条目，才得进入正式引用。

## 方向综述与 PPT

围绕要回答的研究问题，按方法类别组织证据。把跨论文的可比条件写进比较表，供写作和 `paper-to-pptx` 的多论文方向汇报模式复用。

| 论文与原文位置 | 方法类别 | 数据集与划分 | 对比基线 | 指标与值 | 评估条件 | 可比性与局限 |
| --- | --- | --- | --- | --- | --- | --- |
| 填可核查的论文 ID、表号或章节 | 填分类理由 | 填版本、划分、任务 | 填具体设置 | 只填原文明确给出的值 | 填预算、种子或测试条件 | 标出可比范围和待核项 |

各主题至少留一条有代表性的证据。训练设置、数据或指标不同的结果分开陈述。仅见摘要的条目可以用于覆盖范围和待阅读清单。

## 两个版本的分工

官方 1.2.2 走 `literature-search` 的 DeepXiv 补检索模式。增强版 `0.2.4`（源码提交 `232d95a8e67592114b14b837dec5857d0633e3a6`）提供种子 PDF 报告器、证据缓存和限流处理。其 `report build` 即使关闭 DeepXiv 在线扩展，也要求 OpenAI 兼容模型密钥，且本地语料只包含种子论文。ResearchBox 消费已有证据文件，生成综述时使用自身的核验和写作流程。
