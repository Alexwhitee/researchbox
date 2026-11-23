# SELFUSE: 仅自用的边界

2026-11-20 确认：这套 skill **只自用，不对外发布**。因此各来源的许可证只做登记（`LICENSES.md`），不做换源、重写或合规处理。

## 在这个前提下可以做什么

- 在本机、自己的研究和学位论文里使用全部 skill，包括来自 CC BY-NC-SA 4.0、PolyForm Noncommercial 1.0.0 的内容，以及无 LICENSE 来源的内容（`exemplar-learning` 的索引、`data-plotting` 与 `plot-from-image` 的样式脚本）。
- 保持仓库私有，用 git 记录改动。

## 一旦要分享，先处理什么

按风险从高到低：

1. **无 LICENSE 的来源**：`oral-paper-skill`（`exemplar-learning` 及其他几个 skill 的借鉴部分）、`paper-plot-skills`（`data-plotting`、`plot-from-image` 的 `assets/styles/`）。没有授权，不能分发其文本或代码，只能换源、重写或删除。
2. **PolyForm Noncommercial**：`academic-writing-skills`（`latex-thesis-zh`、`academic-defense-beamer`、`thesis-literature` 的一部分）。只能非商业分发，并要附带其许可条款。
3. **CC BY-NC-SA 4.0**：Supervisor-Skills 的 12 个 skill 与 `docs/handbook/zh/`，以及由它们改写的 `latex-toolkit`、`paper-pipeline`、`rebuttal-writer`、`reference-verifier`、`stats-audit`、`survey-paper-writer`。非商业，衍生作品需同协议共享，整个发布物会因此带上这个约束。
4. **类型待核的 LICENSE**：`LICENSES.md` 里标"待核"的来源，需要逐个打开确认。

详细清单见 `LICENSES.md`。这份文件不构成许可证审查结论。

> 注（2026-11-23）：本文里出现的部分 skill 名已在精简中并入其他 skill 或删除，旧名到新位置的对照见 `docs/SLIMMING.md`。这里的旧名按"来源登记"保留。
