# 交接产物：FigurePlan / FigureSpec / RenderAudit

## 目录

1. 分析阶段的三个产物
2. FigurePlan v1
3. FigureSpec v1
4. RenderAudit v2
5. 规则

## 1. 分析阶段的三个产物

字段与 JSON 形状的权威定义在对应 reference 里，这里不重写：

- Semantic Architecture Handoff v1（`academic-figure/SemanticArchitecture@1`）→ `analyze-repo.md`
- Figure Plan v1（`academic-figure/FigurePlan@1`）→ `analyze-paper.md`
- ReferenceAnalysis v1（`academic-figure/ReferenceAnalysis@1`）→ `analyze-reference-figure.md`

绘图阶段内部再产出下面三个对象。内部对象存成 JSON，除非用户要求，不必给用户看。

## 2. FigurePlan v1

```text
schema: academic-figure/FigurePlan@1
source_revision, venue
sources[]: {kind, uri_or_absolute_path, revision_or_page, evidence}
figures[]: {
  figure_id, figure_type, priority, communication_goal, claim_scope[], hero_element,
  required_nodes[], required_connections[], authority_boundaries[], secondary_context[],
  forbidden_claims[], forbidden_connections[], aspect_ratio, final_width_mm,
  style_profile_hint, reference_assets[],
  open_questions[], confidence, review_status: pending|confirmed|waived
}
```

组件与连线都是语义的、有证据支撑的。代码目录的数量不是图的层级，也不是配色决定。

## 3. FigureSpec v1

```text
schema: academic-figure/FigureSpec@1
figure_id, plan_revision, sources[], prompt (internal), aspect_ratio, final_width_mm
topology: {components[], connections[], groups[], authority_boundaries[]}
visible_text[], caption_notes[], layout
style_profile: classic-technical|pastel-airy-ui|illustrated-modular|reference-led
style_preset, style_source, style_grammar, semantic_color_roles
style_selection: pending|confirmed|waived (render-ready rejects pending or missing)
reference_images[]: checked absolute local paths or recent-conversation descriptors
must_not_claim[], forbidden_connections[], negative_constraints[]
prompt_review: requested|confirmed|waived
prompt_reviewed_sha256: required only when prompt_review is confirmed
workspace_root: absolute declaration that must match the runtime-trusted root
output_path: absolute path inside that root
```

内部 `prompt` 是渲染器输入，不是必须给用户看的交付物。`prompt_review` 为 `waived` 时，prompt 只存在工作文件里，不贴进聊天回复。完整 schema 见 `draw-figure-spec.md` 和 `assets/figure-spec.schema.json`。

## 4. RenderAudit v2

```text
schema: academic-figure/RenderAudit@2
figure_id, render_revision, image_path, image_sha256, spec_sha256
spec_validation: {status}
image_inspection: {status, evidence}
nodes[]: {id, status, evidence}
edges[]: {id, from, to, kind, direction, line, label, status, evidence}
checks: {semantic_topology, visible_text, background, layout,
         style_fidelity, accessibility} (each: {status, evidence})
pass, defects[], targeted_edit, semantic_edits_used, semantic_edits_remaining
```

状态为 `pass|fail|unverified`。精确的版本绑定、完整图覆盖和汇总通过条件见 `draw-render-audit.md`。旧的 v1 审计只作历史保留；新渲染必须有 v2 检查记录。

## 5. 规则

- 每次只规划一张图，最短的 FigurePlan 只要能消除科学歧义。路径上的站点即使次要也留在图里；`secondary_context` 只放不改变路径的背景信息。
- 有参考图时，可迁移的风格语法优先于会议刻板印象和预设默认值。匹配构图、标记语言、插画程度、区域处理、字体、间距、箭头语法、强调和语义色。除非是用户自己的重绘或修改基线，不复制参考图的主张、标签、品牌或拓扑。
- 只有当未决选择会实质改变结果、用户要求审阅、或必需内容仍是占位符时，才做计划审阅；否则记 `review_status: waived` 并继续。无关回复从来不算确认。
