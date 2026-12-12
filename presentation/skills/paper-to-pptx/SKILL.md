---
name: paper-to-pptx
description: Create a Chinese academic PPTX from a paper, reading notes or a verified comparison of several papers,
  with source figures and speaker notes. Use when asked for 论文做 PPT、组会文献汇报、研究方向综述 PPT、组会项目进展 PPT or a conference deck.
metadata:
  stage: slides
---

# paper-to-pptx

## Overview

Create a Chinese academic presentation from a paper or reading notes, with source figures, provenance and speaker notes.

## When to use

Use when asked for 论文做 PPT、组会文献汇报、中文文献报告 or a paper-based conference deck.

## When NOT to use

For a thesis defense using a school template, use `defense-pptx`.

## 多论文方向汇报

有多篇论文、证据比较表或方向综述笔记时，采用 [综述的证据地图](static/fragments/paper_type/review.md) 组织幻灯片。还没有比较表时，先用 `literature-review-zh` 的方向综述模式。按研究问题和方法类别安排主题页，用比较表说明数据、基线、指标、评估设置与可比范围。每项结果标出原论文及表号、图号或章节。只在设置相同或差异已控制时比较数值。

完成素材核验后，按下方通用流程制作带来源和讲稿的 PPTX，并运行同一套 PPTX 结构与视觉检查。单篇综述文章按自己的来源讲解，多篇方向汇报中的跨论文判断需要附比较条件和证据来源。

## Routing protocol

For managed projects, refresh workflow `status` and use its valid `evidence_scope` for claim wording, units and scope. Cite claim IDs and source locations in slide notes. Preserve restrictions and conflicting outcomes. Mark blocked observations as provisional and untested statements as questions. Revalidate stale evidence before reuse.

For a project progress meeting, accept the research handoff Markdown, its linked raw evidence, the current claim ledger, and the audience and duration. Use the core workflow with a project outline in place of the paper-type fragment. Organize slides around the question, progress, failures, open decisions and next actions. Retain source links and claim IDs in notes. For unmanaged projects, use the ledger's current wording for established results and label preliminary observations. Apply the same terminology, rendering and final PPTX audit below; when only asked to prepare a handoff, a Markdown report is sufficient.

For an edit to an existing deck, reuse its paper source, narrative, terminology, and assets.
Change the requested slides and any affected cross-slide references; do not rerun paper intake
or rebuild the deck's story unless the request requires it. Inspect changed slides and run the
existing final PPTX audit before delivery. A requested outline or explanation alone does not
require creating a deck.

For a new task, load the core and matching resources below. Reuse already loaded guidance on follow-ups; load more only when the task needs it.

### 1. Load the manifest and the core layer

Read [manifest.yaml](manifest.yaml). It declares the `paper_type` axis, the allowed values, and the file paths each value maps to.

Also read every file listed under `always_load`. These hold the purpose and core principle, the lean operating mode and toolchain policy, the 9-step workflow spine, and the output/quality rules that apply to every deck, plus the shared Terminology Ledger used to keep technical terms consistent across slides.

### 2. Classify the paper type

Decide the `paper_type` value using the manifest's `detect:` hint and the source:

- `discovery` — discovery / mechanism papers (question-to-evidence arc). Default.
- `methods` — methods / AI / tool / algorithm papers (problem-to-solution arc).
- `resource` — resource / dataset / atlas / omics / benchmark papers (workflow-to-validation arc).
- `clinical` — clinical / population / intervention studies (design-to-inference arc).
- `materials` — materials / chemistry / physics / engineering papers (property-to-mechanism / design-to-performance arc).
- `review` — reviews / perspectives / commentaries / meta-analyses (evidence-map arc).

State the detected value in one short line to the user before designing slides, so they can correct you cheaply.

### 3. Load the matching fragment

Read the file mapped for the detected `paper_type`. It gives the presentation arc and how to adapt the default slide structure for this type. Do **not** read every fragment in `static/`.

### 4. Build the deck using the loaded material

Apply the loaded fragments in this priority order:

1. Core principles (`core/principles.md`) — the argument is the spine; lean operating mode; accepted inputs; Chinese-by-default language rule.
2. Toolchain policy and fast path (`core/toolchain.md`) — cross-platform Python-first stack, default fast path.
3. Paper-type arc (the loaded `paper_type` fragment) — narrative order and slide structure for this paper.
4. Workflow (`core/workflow.md`) — run the 9 steps end to end.
5. Output and quality rules (`core/output-and-quality.md`) — deliverables, quality gates, fallbacks.

Build the Terminology Ledger (`upstream-shared/core/terminology-ledger.md`) while reading the source, so model names, gene/protein names, datasets, metrics, and abbreviations stay identical across every slide and speaker note.

When a deck is requested, the end product is a real `.pptx`, not only an outline or script. Do not fabricate results, numbers, or figure details.

### 5. Reach for references only when needed

The files under `references/` are deep references, not defaults. Open them on demand per the `references.on_demand` table in the manifest:

- composing/auditing slide layout, visual rhythm, typography, anti-template design, archetypes, on-slide text budget → `references/design-and-layout.md`.
- selecting, extracting, cropping, and quality-checking figure/table assets → `references/figure-assets.md`.
- running the self-review/corrective revision loop, severity grading, programmatic PPTX checks, rendered-preview policy, and final verification → `references/self-review.md`.

When a real PPTX has been generated, run `scripts/audit_pptx_quality.py` unless the file is unavailable. Treat high-severity findings as blockers, revise the deck, then re-run the audit and record the final result in `output/qa_report.md`.

## Boundaries

Keep sources and author decisions traceable. Use only authorized inputs and confirm before sharing or scheduling work.
