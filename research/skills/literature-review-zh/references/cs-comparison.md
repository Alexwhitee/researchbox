# 计算机研究证据比较

1. 从已去重的文献池和证据卡开始。核对 DOI、预印本版本或正式发表记录。同一工作的不同版本共用 `work_id`，保留各自的 `paper_id` 与出处。只有同名标题时，核对身份再合并。
2. 对会影响论断的数字查原文表格、图或方法段。每行记一个设置及结果的原文位置，附任务、数据版本、划分、基线、指标、单位、算力或测量条件、代码状态。摘要行记作摘要证据。未知字段留空，不能用近似的设定补齐。
3. 对照全文的协议再比较。同一工作在相同设置中报告不同数值时保留两条记录和来源。有分割、负载、检索范围、预算或定义差异时写出不可比原因。相同字段只能作为候选比较条件。
4. 相关工作引用正式版本时仍保留实际读到该结果的版本。查新使用可核实的任务与方法字段。计划实验时把不可比原因交给 `experiment-plan`，由对应实验卡安排公平对照。只有作者明确要做系统综述筛选时才转到 `sr-screener`。

可从已有证据卡整理成每行一个 JSON 对象，字段均用字符串。最低字段为 `paper_id,title,version,read_scope,source`。只有经核验的同一工作才填相同 `work_id`。可选字段为 `task,dataset_version,split,baseline,metric,unit,resources,result,locator,code_status,noncomparable_reason`。`version` 取 `preprint/published/unknown`，`read_scope` 取 `abstract/full_text`。

```bash
python scripts/build_comparison_table.py --input extracted.jsonl --output cs-comparison.csv
```

报告核心相似与分歧的证据、暂不可比项和下一步核查点。相同来源无冲突的全文数值合并成一行，并保留所有原文位置。
