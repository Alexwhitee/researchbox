# 正文引用与文献内容的一致性核查

## 目录

1. 适用范围与前提
2. 准备输入
3. 证据等级
4. 判定类别
5. 逐条记录格式
6. 修改规则
7. 报告结构

## 1. 适用范围与前提

检查“正文这句话是否真的能由这篇被引文献支持”。适合综述、Related Work、文献综述章节这类引用密集的文本。

输入：含引用的 `.tex` 和对应的 `.bib`。作者自己的实验结果与论断是否吻合不在这里，转 `integrity-audit`；`.bib` 条目本身是否真实、元数据是否正确，转 `citation-checker`（或用本 skill 的存在性检查）。

## 2. 准备输入

```bash
python scripts/review_alignment/prepare_alignment.py --work-dir <含 .tex 和 .bib 的目录> [--tex 文件名] [--bib 文件名]
```

生成 `alignment_input.json`：每处引用的 bibkey、行号、所在句子，以及每篇被引文献的元信息和证据。脚本只做抽取，不判断、不改文件。`--tex`、`--bib` 只接受目录内的文件名，不接受路径。被注释掉的引用不会被计入。

输出里的 `warnings` 要先读：`missing_in_bib` 的 key 是候选的 `fake_citation`；`title_only` 的文献没有摘要，结论只能是 `cannot_check`。

## 3. 证据等级

| 等级 | 含义 | 可以下的结论 |
|---|---|---|
| `pdf_excerpt` | 有本地 PDF 前几页 | 可判 supported / weak_support / contradictory 等 |
| `abstract` | 有摘要 | 同上，但涉及具体数值、实验细节、方法步骤的句子只能判 `cannot_check` |
| `title_only` | 只有题名 | 只能判 `cannot_check` |
| `none` | `.bib` 中没有该 key | `fake_citation`（key 错误或缺条目），需确认是笔误还是编造 |

证据优先级：PDF 摘要段 > `.bib` 的 abstract > 仅凭题名。不凭记忆补全文献内容，也不用没有证据支撑的“常识”判定通过。

## 4. 判定类别

| 类别 | 级别 | 含义 | 处理 |
|---|---|---|---|
| `fake_citation` | P0 | 文献不存在，或 `.bib` 缺该条目 / key 错误 | 报告；经作者同意后可改 key 或删引用 |
| `wrong_citation` | P0 | key 与文意不符，张冠李戴 | 报告；经作者同意后可改成正确的 key |
| `contradictory_citation` | P0 | 正文描述与论文内容相反 | 报告；经作者同意后最小改写该句 |
| `weak_support` | P1 | 论文只是提到该概念，没有深入论证或给出结论 | 只警告 |
| `overclaim` | P1 | 论文做了此事，但“首创/首次/核心”等定位过度 | 只警告 |
| `style_issue` | P2 | 语序、措辞 | 跳过，不记入报告 |
| `supported` | OK | 证据明确支持该句 | 记录证据位置 |
| `cannot_check` | 警告 | 证据不足以判断 | 保持原样，写入警告，说明缺什么证据 |

无法确定是否属于 P0 时一律按 `cannot_check` 处理，不按 P0 改。

## 5. 逐条记录格式

每条引用至少记录：

- bibkey、行号、原句
- 被引文献的题名、DOI
- 证据等级和用到的证据片段（原文摘录，不要改写）
- 判定类别与一句话理由

`supported` 也要给出支持它的证据片段位置；给不出就不是 `supported`。

## 6. 修改规则

默认不改任何文字。只有同时满足以下条件才提出修改：

1. 判定是 P0，且证据明确（不是 `cannot_check`）。
2. 作者已经同意修改（逐条或明确说“按报告修 P0”）。
3. 修改范围只限于“包含该引用的那一句”，保留所有 LaTeX 命令结构；不整段重写，不改没有引用的句子，不引入新的 bibkey（修正错误 key 除外），不编造论文内容。
4. 修改前后各保存一份，并在报告里列出旧句、新句和理由。

P1 只警告，P2 跳过。不为了改而改。

## 7. 报告结构

- Summary：引用总数、各类别数量、`cannot_check` 数量及缺证据的原因
- Critical Fixes (P0)：逐条给出原句、文献实际内容（带证据片段）、问题类别、建议改法
- Warnings (P1) 与 `cannot_check`：只列，不改
- 本次使用的证据范围：多少条是 PDF 摘要段、多少条只有摘要、多少条只有题名
- 如果评审由同一个 agent 完成，注明这是自评，没有独立复核
