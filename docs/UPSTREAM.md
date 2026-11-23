# UPSTREAM: Supervisor-Skills 的同步策略

## 现状

- 上游是 HKUSTDial 的 Supervisor-Skills（CC BY-NC-SA 4.0）。上游副本放在仓库外的 `../<仓库目录名>-extras/Supervisor-Skills/`（与本仓库同级），自带 `.git`，**不入本仓库**；对比时用 `--upstream <路径>` 或环境变量 `SUPERVISOR_SKILLS_DIR` 指定，只用来对比。
- 它的 12 个 skill 在 `paper/skills/` 里，是**带少量本地改动的拷贝**，不是逐字拷贝：
  `benchmark-paper-template`、`deep-research`、`drawio-reconstruction`、`figure-designer`、`idea-evaluator`、`intro-drafter`、`paper-polish`、`paper-writer`、`pre-submission-reviewer`、`rebuttal-guidance`、`tech-paper-template`、`vibe-research-workflow`。
- `docs/handbook/zh/`、`docs/handbook/en/` 也是上游的拷贝。对比脚本只覆盖 `skills/`，handbook 需要对比时手工 `diff -r`。

## 本地改动清单（2026-11-20 用 `scripts/upstream_diff.py` 实测）

| 改动 | 涉及 | 原因 |
|---|---|---|
| frontmatter 增加 `metadata.stage`（+2 行，`idea-evaluator`、`tech-paper-template` 为 +4/-2） | 全部 12 个 | 生成各项目 `INDEX.md` 需要 |
| 删去 "(separate plugin)" 字样（共 8 处删除行） | `idea-evaluator`、`intro-drafter`（`references/paper-types.md`）、`pre-submission-reviewer`、`tech-paper-template`（SKILL.md 与 `references/paper-types.md`） | 所有 skill 现在在同一仓库 |
| 追加 5 条兄弟 skill 排除项和一个 Boundaries 小节（+19/-1，只追加，未改原句） | `pre-submission-reviewer` | 第 4 阶段审查类对称化，见其 `PROVENANCE.md` |
| 行尾：上游为 CRLF，本仓库为 LF | 全部 | 仓库使用 `* -text`，不做行尾转换；对比时脚本忽略行尾 |

其余 skill 的正文内容与上游一致。每个 skill 的 `PROVENANCE.md` 记录它自己的改动。

## 上游更新时怎么合

1. 在上游副本目录（见上）里更新它（它自己是一个 git 仓库，用 `git pull`）。
2. `python scripts/upstream_diff.py -v`：列出每个 skill 与上游的差异，`-v` 带出改动的行。
3. 对每个有上游更新的 skill 做三方合并：**保留**本地 frontmatter 的 `metadata.stage`、"(separate plugin)" 的删除，以及 `pre-submission-reviewer` 的追加内容；**接受**上游对其余正文和 `references/` 的改动。
4. 上游新增 skill：先看它是否与现有 skill 重叠，再决定是否收入，收入时补 `PROVENANCE.md`、`metadata.stage`，并重生成 `INDEX.md`。
5. `python scripts/lint_all.py`，全绿后提交；在受影响 skill 的 `PROVENANCE.md` 里更新改动说明。

## 注意

- 不要用上游文件整体覆盖本地 skill，会丢掉 frontmatter 的 `stage` 和第 4 阶段的追加。
- 合并时遇到上游改了本地也改过的同一段，以上游为准，再把本地意图重新追加一遍，并在 `PROVENANCE.md` 里记下。
- `README.md` 与 `llms.txt` 对上游 skill 数量的说法不一致（后者写 11 个，目录里实际 12 个），以目录为准。

> 注（2026-11-23）：本文里出现的部分 skill 名已在精简中并入其他 skill 或删除，旧名到新位置的对照见 `docs/SLIMMING.md`。这里的旧名按"来源登记"保留。
