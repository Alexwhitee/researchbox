# JSON spec 格式（render_flowchart.py）

`render_flowchart.py --spec <spec.json> --out <out.svg>` 读取的 JSON 结构，字段取自脚本实现。

## 顶层字段

| 字段 | 必填 | 默认 | 说明 |
|------|------|------|------|
| `nodes` | 是 | - | 节点数组 |
| `edges` | 否 | `[]` | 连线数组 |
| `groups` | 否 | `[]` | 分组框（每个分组占一列） |
| `order` | 否 | 出现顺序 | 节点 id 列表，决定同一列内的上下顺序 |
| `title` | 否 | - | 标题 |
| `width` / `pad` / `col_gap` / `gap_y` / `node_w` / `rx` / `wrap` | 否 | 1200 / 28 / 78 / 42 / 280 / 12 / 16 | 画布宽、边距、列间距、行间距、节点宽、圆角、每行字数 |

## 节点、连线、分组

```json
{
  "groups": [{"id": "g1", "title": "数据处理", "col": 0}],
  "nodes": [{"id": "a", "label": "输入数据校验", "type": "start", "group": "g1"}],
  "edges": [{"src": "a", "dst": "b", "label": "是"}]
}
```

- 节点：`id`、`label`（含 `\n` 时按其换行）、`type`（默认 `process`，常用 `start` / `process` / `decision` / `end`，形状映射见 SKILL.md「图形语义」）、`group`（可选，指向分组 id）。
- 连线：`src`、`dst`（注意不是 from/to）、`label`（判断分支写“是/否”）。
- 分组：`id`、`title`、`col`（列号，从 0 开始）。

脚本会把非 ASCII 字符转成 HTML 数字实体，生成后用 `validate_flowchart_style.py` 自检。
