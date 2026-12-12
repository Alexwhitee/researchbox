# 工作记录与续跑

## 入口

在已加载的 research-idea 技能目录运行。下文 DIR 表示课题内的独立工作目录。所有路径字段相对 DIR，不能用绝对路径、上级目录或越界链接。JSON 输入文件可换成标准输入。脚本使用 Python 3.9+ 标准库，不请求模型或网络。

```bash
python scripts/idea_run.py DIR init request.json
python scripts/idea_run.py DIR position position-input.json
python scripts/idea_run.py DIR pool candidates.json
python scripts/idea_run.py DIR status
```

后续命令均为 `python scripts/idea_run.py DIR 动作 输入.json`。先核实本课题的 `PIPELINE.md`，只在没有旧调查时 init。每次成功提交之后读取 next、current、candidates 和 revisions_left。所有写操作由一位主持者串行提交。每次先原子保存回执，再更新 idea-state.json，续跑以 status 重新核对的结果为准。不同项目或新的研究目标另开目录。输入去掉个人标识、内部代号和凭证，检索只用公开概念。原件保留在作者处，运行记录只收脱敏文本。报告中不写运行路径。

## 1. 定位与候选

- init 接收 `{"goal":"判断小样本排名能否复现","resources":"仅 CPU，标注预算未知","limit":3}`。limit 是全课题实质返修次数。仅在作者确实限制候选数或禁止重新探索时，增加原话 budget_boundary。
- 通过 literature-search 核对 DOI 或 OpenAlex ID。只有题名或 arXiv 时先按题名、作者、版本消歧，不能拿不确定的同名工作追踪。对每个种子在该技能根目录执行 `python -m scripts.openalex_helper --json-envelope citation-network W123 --refs-limit 30 --cited-by-limit 50`，将有效 JSON 各自存到 DIR 下。W123 换成已确认 ID。兼做跨分支查询，逐条筛查后再确定最接近的工作。没有可用种子或接口全部失败时在 gaps 中记录，保留已有工作，不捏造空图。
- 用 paper-deep-reader 的 card 模式准备 source_bundle.json。核对论文标识、版本与阅读范围。PDF 使用真实 pdf_page。无页码的 source map 使用 unlocated_blocks 的 id，将 page 换成 block。仅有摘要或节选时 depth 填 abstract 或 excerpt。全文中的摘要也不能充作机制或结果的正文证据。把研究脉络写到 DIR/research-map.md，包括对照表、反例、定位、证据局限与 O/R 编号。无证据时写明已尝试步骤和缺口。
- position 示例中的 record_id 来自文献池去重文件。每个 R 记录一个决定性事实与连续短引，其他事实和页码留在 map。版本与证据指纹由脚本生成。每次新增决定性证据重新提交完整 position，保留原 R 编号。截断、部分失败或回退时写 coverage_limit，若影响关键判断则写 gaps。引文边仅说明引用关系。

```json
{
  "networks":["network.json"],
  "facts":{"R1":{"record_id":"paper-a","bundle":"cards/R1/source_bundle.json","depth":"fulltext","page":2,"quote":"We report aggregate variance for paired resampling."}},
  "closest":"R1","baseline":"配对重采样","simple":"固定排名","alternative":"标注偏差",
  "test":"按规模分层并固定标注，比较翻转率","coverage_limit":"单层上限内比较","gaps":[]
}
```

- pool 接受 `{"candidates":[{"source":"author","question":"规模是否影响排名？","hypothesis":"小样本更易翻转","mechanism":"抽样噪声","draft":"在固定模型对上，小样本更易翻转。"}]}`。生成项 source 用 generated。脚本按提交顺序分配 I1、I2，优先处理作者备选。原始输入和决策回执分别保留在 revisions、novelty 下。二次探索只允许在 next 为 pool 时提交一次，另加 reason 说明新证据或新解释。已退出方向不得换词再入池。

## 2. 查新与审查

按 [逐主张查新](novelty-check.md) 提交 decide 和 supplement。按 [审查轮次](review-rounds.md) 提交 review。每个候选独立留痕，候选淘汰时审查其退出依据。必要时读取 idea-state.json 中对应候选的回执相对路径，不能只凭状态摘要作决定。

```json
{"candidate_id":"I1","round":1,"channel":"peer","refs":["R1"],"finding":"前作只比较了均值","counterargument":"标注噪声足以解释现象","resolution":"增加固定标注的对照"}
```

channel 只能按实际渠道填 independent、peer 或 self-review。先处理评审发现的实质问题，再提交已解决判断。未决否决意见返回 decide 或 revise。每轮按指定任务作新的判断。自审仅可给受限建议。使用者更改资源或轮次时提交 update，如 `{"resources":"仅 CPU，最多一小时"}` 或 `{"tasks":[{"task":"合并价值、区分和投入复核","resources":true}]}`。依赖资源的轮次标 true，至少一次复核投入。已有快照按候选和轮次校验，旧记录缺快照则补审。旧版单独报告可继续阅读，升级时从实际材料重建工作记录。

## 3. 改稿、选版和终止

- 仅标题或措辞调整时保留科学核心字段和主张原句。用 title 提交 `{"candidate_id":"I1","title":"新的展示标题"}`，其余编辑只改交付文稿。完整报告的假设和查新结论须对应当前记录，复制旧版报告会被检查。
- 只有明确的研究缺陷需要实质改稿时才用 revise。提交 candidate_id、reason 和 proposal，proposal 与上述候选同形。提交时扣一次预算，保存前后稿。中断后若 next 为 compare，只继续比较，不重写提案。
- 对新版抽取主张，按同一查新办法补检索。把新增证据合入 position。把前后两版和相同的合并证据分别交给审查者，判断旧稿是否也被新增反证推翻。compare 的 searches 只列新增文献池，脚本并入历史记录。示例为 `{"candidate_id":"I1","searches":["search/new"],"before_review":"无法排除标签波动","after_review":"固定标签能区分两种解释","choice":"after","improvement":"testability","reason":"同预算下增加有效负对照"}`。
- 只有 contribution、testability、defect 三类改善可选 after。其余选 before，记录失败原因，不重复同一修订。即使预算为零，仍按 next 补做查新和审查。若无实质改善、无新信息或预算耗尽，停止改稿，报告剩余缺陷。有未解决的关键问题时不得移交。
- next 为 report 时按实际 outcome 成稿。resolve_gap 表示暂停并说明重启条件，另有可处理候选时先处理。缺口妨碍完成时用 insufficient 和恢复位置。把 DIR 相对课题的路径、当前候选、结论与下一步追加到课题 PIPELINE.md。续跑先查 status，不能复制旧状态或重置预算。
