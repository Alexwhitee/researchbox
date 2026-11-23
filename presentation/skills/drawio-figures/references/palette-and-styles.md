# draw.io 配色方案与 style 速查

## 目录

1. 配色方案
2. 常用 style 速查

### 配色方案

**不要每张图都用紫色主题**——根据论文领域选择合适的配色方案。以下提供 4 套经过审美验证的配色，每套都包含主色、辅色、强调色、背景色：

**方案 A：学术蓝灰**（适合：计算机网络、系统架构、工程类）
- 主色：#1565C0（深蓝）→ 标题横幅、主分组框边框
- 辅色：#E3F2FD（浅蓝）→ 分组框背景、卡片背景
- 强调色：#FF6F00（琥珀橙）→ 核心模块、编号圆、强调标签
- 中性色：#ECEFF1/#CFD8DC（蓝灰）→ 辅助区域、子分组
- 文字：#1A237E（深蓝黑）→ 标题；#37474F（深灰蓝）→ 正文
- 标题胶囊：fillColor=#1565C0; gradientColor=#1976D2; fontColor=#FFFFFF

**方案 B：粉紫渐变**（适合：AI/深度学习、数据科学、生物信息）
- 主色：#7B1FA2（深紫）→ 标题横幅
- 辅色：#F3E5F5（浅紫）/ #FCE4EC（浅粉）→ 背景
- 强调色：#C2185B（品红）→ 空心字、强调标签
- 标题胶囊：fillColor=#5C6BC0; gradientColor=#7986CB; fontColor=#FFFFFF
- 编号圆：fillColor=#FFD54F; strokeColor=#E65100（金黄）

**方案 C：翠绿自然**（适合：物联网、智慧农业、环境科学、可持续发展）
- 主色：#2E7D32（深绿）→ 标题横幅
- 辅色：#E8F5E9（浅绿）/ #F1F8E9（浅黄绿）→ 背景
- 强调色：#E65100（深橙）→ 核心模块、警告标签
- 中性色：#EFEBE9（暖灰）→ 辅助区域
- 标题胶囊：fillColor=#2E7D32; gradientColor=#43A047; fontColor=#FFFFFF

**方案 D：科技深色**（适合：安全、密码学、区块链、网络攻防）
- 主色：#263238（深蓝灰）→ 标题横幅
- 辅色：#ECEFF1（冰灰）/ #E8EAF6（淡蓝灰）→ 背景
- 强调色：#D32F2F（警示红）→ 安全告警、攻击路径
- 辅助强调：#00897B（青绿）→ 防御措施、安全模块
- 标题胶囊：fillColor=#263238; gradientColor=#37474F; fontColor=#FFFFFF

**配色选择规则**：
1. 在画图指令的"领域识别"步骤中确定论文领域
2. 按上表选择最匹配的方案（默认方案A，不再默认紫色）
3. 整图只用一套方案的颜色，不要跨方案混搭
4. 如果用户有明确的颜色偏好或参考图，优先按用户要求

**配色审美原则**：
- **同一张图最多用 3 种主色**（主色+辅色+强调色），过多颜色显得杂乱
- **强调色只用在 1-2 个核心元素上**，不要到处都是强调色
- **背景色要够浅**（接近白色），保证文字对比度
- **相邻分组用同色系深浅区分**，而非不同色系——如浅蓝/中蓝/深蓝，而非蓝/绿/橙
- **同心嵌套图必须用 ColorBrewer 单色系渐变**：学术论文中同心/洋葱图的标准做法是**同一色相从浅到深**（sequential palette），不是多色跳跃。核心更深更饱和，外层逐渐变浅——这符合视觉层级（深=重要）且灰度打印也能区分。**人眼必须能在 0.5 秒内分辨出每个层级**。
  - **推荐色板**（按论文领域选择，从外层到核心）：
    - Blues（计算机/工程/通用）：`#eff3ff` → `#bdd7e7` → `#6baed6` → `#3182bd` → `#08519c`
    - Greens（物联网/农业/环境）：`#edf8e9` → `#bae4b3` → `#74c476` → `#31a354` → `#006d2c`
    - Purples（AI/生物信息/数据科学）：`#f2f0f7` → `#cbc9e2` → `#9e9ac8` → `#756bb1` → `#54278f`
    - BuPu（安全/密码学，蓝到紫渐变）：`#edf8fb` → `#b3cde3` → `#8c96c6` → `#8856a7` → `#810f7c`
  - 3 层取索引 0/2/4，4 层取 0/1/3/4，5 层全取
  - 核心层（最深色）的文字用 `#FFFFFF` 白色，其他层用 `#1A237E` 或 `#333333` 深色
  - **禁止**：多色跳跃（粉+灰蓝+深紫）、全图同一浅色、自创配色——ColorBrewer 色板经过色觉无障碍和灰度打印验证，不要自己发明颜色

如用户要求用 TikZ 统一色板，则按 drawBlueFill/Line 等映射。

### 常用 style 速查

| 元素 | 关键 style 片段 |
|------|---------------|
| 主标题框 | `rounded=1;fillColor=#FCE4EC;strokeColor=#C2185B;strokeWidth=3;shadow=1;` |
| 深色横幅（紫底白字） | `rounded=1;fillColor=#7B1FA2;strokeColor=#9C27B0;fontColor=#FFFFFF;fontSize=18;fontStyle=1;shadow=1;` |
| 横幅（蓝灰） | `rounded=1;fillColor=#E8EAF6;strokeColor=#7986CB;strokeWidth=2;arcSize=40;` |
| 横幅（紫灰） | `rounded=1;fillColor=#E0D8F0;strokeColor=#A090C0;strokeWidth=2;arcSize=40;` |
| 标题胶囊（蓝底白字） | `rounded=1;fillColor=#5C6BC0;strokeColor=#7986CB;fontColor=#FFFFFF;fontStyle=1;shadow=1;` |
| 标题胶囊（棕色系） | `rounded=1;fillColor=#EFEBE9;strokeColor=#BCAAA4;fontColor=#4E342E;fontStyle=1;` |
| 强调标签（粉色） | `rounded=1;fillColor=#FCE4EC;strokeColor=#F48FB1;fontColor=#C2185B;fontStyle=1;arcSize=30;` |
| 内容卡片 | `rounded=1;fillColor=#FFFFFF;strokeColor=#BDBDBD;shadow=1;` |
| 编号圆（金黄） | `ellipse;fillColor=#FFD54F;strokeColor=#E65100;fontColor=#E65100;fontStyle=1;strokeWidth=3;` |
| 散布关键词（强调色） | `text;html=1;fontColor=【方案强调色】;fontStyle=3;fontSize=9;` |
| 散布关键词（灰） | `text;html=1;fontColor=#888;fontStyle=2;fontSize=9;` |
| 竖排文字 | `text;html=1;horizontal=0;fontSize=10;fontStyle=1;` |
| 入口/出口框 | `rounded=1;fillColor=#FFFFFF;strokeColor=#999;fontSize=12;` |
| 链条圆（粉紫渐变） | `ellipse;fillColor=#F0E8F5;strokeColor=#8E6CA8;fontStyle=1;fontColor=#4A148C;strokeWidth=2;` |
| 链条加号 | `text;fillColor=none;strokeColor=none;fontColor=#E65100;fontSize=20;fontStyle=1;` |
| 链条加号（强调） | `text;fillColor=none;strokeColor=none;fontColor=#C2185B;fontSize=24;fontStyle=1;` |
| 箭头形框 | 用 HTML 的 SVG polygon 实现，draw.io 中用 `shape=mxgraph.arrows2.arrow;` |
