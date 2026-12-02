# 可复跑的通用比较验收

在仓库根目录运行下列命令。演练使用 Python 标准库和 Git，并在临时仓库内创建运行清单、原始指标、比较报告和论断账本。

```bash
python research/skills/result-audit/tests/test_comparison_audit.py -v
```

**数值验收。** 模型案例对同四个样本写出正确性逐项结果，基线为 0.5，候选为 1.0，差值为 50 个百分点。系统案例用冻结的测量轨迹，基线中位数 20 ms，候选 10 ms，比值 0.5。两例都通过现有运行清单和论断账本校验，再走现有稿件链接校验。系统案例的延迟来自可复现夹具。

**行为验收。** 依次注入重复项、错配项、运行失败、原始结果变动、选参重用评测样本、协议晚于实验、缺少选参记录及对照条件不一致。验证报告指出原因，失败和不完整证据不能作为正式论断使用。最后验证账本判定为 `no` 时，稿件不能把这项比较写成已证结论。

文献与投稿用相应技能的离线单测复跑。夹具覆盖预印本和正式版、冲突结果、不同划分、会议届次及 track、范围不符、缺少官方证据和检索失败。

```bash
python -m pytest -q research/skills/literature-review-zh/tests/test_build_comparison_table.py paper/skills/paper-pipeline/tests/test_venue_candidates.py
```
