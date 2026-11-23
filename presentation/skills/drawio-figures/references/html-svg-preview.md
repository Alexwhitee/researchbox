# HTML / SVG 预览与视觉花样库（可选，用于 HTML 预览或在 draw.io 里近似这些效果）

## 目录

1. HTML 预览技术选型（关键教训）
2. 视觉花样库（从真实参考图总结）

### HTML 预览技术选型（关键教训）

**纯 CSS Flexbox/Grid 适合**：三层横向分区（模式A）、流水线链条（模式C）、三栏展开（模式E）——这些都是**规则矩形布局**。

**必须用 SVG 的场景**：3D 透视梯形/菱形嵌套（模式B）、散布关键词自由定位、放射线装饰、弧形连接线。**禁止用 CSS clip-path + preserveAspectRatio="none" 模拟梯形**——高度不可控会导致布局崩溃。

**CSS + 内嵌 SVG 混合模式**（模式F 专用）：整体页面用 CSS Flexbox 布局（行、侧栏、中心区），但在需要精确绘制的子区域内嵌 `<svg>` 元素——如 3D 圆柱体网络节点、树状连线、汇聚箭头。**规则**：
- CSS 负责宏观布局（行排列、侧栏、区块间距）
- SVG 负责微观精确绘制（圆柱体、连线、箭头、圆点）
- **SVG 和相邻 CSS 元素的对齐**：SVG 高度必须和相邻 flex 容器的高度一致，相邻 flex 容器内的子元素用 `justify-content: space-between` + 固定 `height`（等于 SVG 高度）实现等分，确保 SVG 内元素的 y 坐标和 CSS 子元素的垂直中心对齐（反复踩坑的规则）

**SVG 实现规则**：
- 整张图用单个 `<svg viewBox="0 0 W H">` 包裹，所有元素（梯形、文字、标签、侧栏）都在 SVG 内用绝对坐标
- **不混用 SVG 和 CSS 布局**——要么全 SVG（模式B/D），要么全 CSS（模式A/C/E），**模式F 除外**（模式F 用 CSS 整体布局 + 局部 SVG 绘制精确图形）
- 3D 透视梯形用 `<polygon>` 画4个面（前面板+顶面+左侧面+右侧面），不同透明度 fill 模拟光影
- 文字用 `<text>` + `text-anchor="middle"` 精确定位
- 竖排文字用 `writing-mode="tb"`

### 视觉花样库（从真实参考图总结）

**SVG 3D 圆柱体网络节点**（模式F核心元素）——用于展示 GAN/CNN/RNN 等网络模型：
```html
<!-- 单个3D圆柱体：底面椭圆+侧面矩形+顶面椭圆+文字 -->
<g>
  <ellipse cx="90" cy="42" rx="36" ry="9" fill="#c4b0d8" stroke="#8a6ca6" stroke-width="1"/>
  <rect x="54" y="22" width="72" height="20" fill="#c4b0d8" stroke="none"/>
  <line x1="54" y1="22" x2="54" y2="42" stroke="#8a6ca6" stroke-width="1"/>
  <line x1="126" y1="22" x2="126" y2="42" stroke="#8a6ca6" stroke-width="1"/>
  <ellipse cx="90" cy="22" rx="36" ry="9" fill="#d8ccec" stroke="#8a6ca6" stroke-width="1"/>
  <text x="90" y="36" text-anchor="middle" font-size="12" font-weight="700"
    fill="#4a2070" font-family="sans-serif">GAN</text>
</g>
```
- 结构：底椭圆（深色）→ 侧面矩形（同色无边框）→ 左右竖线 → 顶椭圆（浅色）→ 文字
- 每对节点中间用 `⇔` 符号连接
- 左右两侧用圆点 `<circle r="4">` + 横线 `<line>` 连接到外部侧栏卡片
- **⚠️ SVG 圆点+横线必须精确连接到侧栏卡片**（反复踩坑）：
  - 横线的起点 x = SVG 左/右边界（如 x=0 或 x=SVG宽度）
  - 横线的终点必须**延伸到 SVG 外部**，与相邻 CSS 侧栏卡片的垂直中心在同一 y 坐标
  - 如果横线看起来"没接上"——通常是 SVG viewBox 裁掉了超出范围的线。解决方法：增大 SVG viewBox 宽度，或用 `overflow: visible` 允许线条超出 SVG 边界
  - **每条横线的 y 坐标必须等于对应圆柱体的垂直中心 y**，不能有偏差
- **6色区分**：紫(GAN)、蓝(CNN)、绿(GRU)、橙(RNN)、黄(GNN)、粉红(LSTM)
- 3行×2列布局，行间距约56px，SVG总高170px
- **与CSS侧栏对齐**：相邻 `.rc-side` 容器必须设 `height: 170px`（=SVG高度）+ `justify-content: space-between`，每个 `.rc-side-item` 设 `height: 44px` + `display:flex; align-items:center`

**SVG 树状连线**（模式F核心元素）——一个父框分叉连到多个子框：
```html
<!-- 父框底部中心 → 垂直线 → 水平线 → 3条垂直分支 → 3个子框 -->
<line x1="96" y1="52" x2="96" y2="64" stroke="#999" stroke-width="1"/>
<line x1="26" y1="64" x2="166" y2="64" stroke="#999" stroke-width="1"/>
<line x1="26" y1="64" x2="26" y2="70" stroke="#999" stroke-width="1"/>
<line x1="96" y1="64" x2="96" y2="70" stroke="#999" stroke-width="1"/>
<line x1="166" y1="64" x2="166" y2="70" stroke="#999" stroke-width="1"/>
<!-- 子框 -->
<rect x="2" y="70" width="48" height="26" rx="4" fill="#f5f2ee" stroke="#d0c8c0"/>
```
- 父框中心 x 坐标 = 水平线中点
- 3个子框等间距分布在水平线下方
- 连线颜色 `#999`，stroke-width 1-1.2

**SVG 汇聚箭头**——左右两条线汇聚到中间一点并带向下箭头：
```html
<svg width="680" height="22" viewBox="0 0 680 22">
  <line x1="95" y1="0" x2="95" y2="10" stroke="#999" stroke-width="1.3"/>
  <line x1="95" y1="10" x2="340" y2="10" stroke="#999" stroke-width="1.3"/>
  <line x1="585" y1="0" x2="585" y2="10" stroke="#999" stroke-width="1.3"/>
  <line x1="585" y1="10" x2="340" y2="10" stroke="#999" stroke-width="1.3"/>
  <polygon points="340,18 336,10 344,10" fill="#999"/>
</svg>
```

**空心描边大字**（SVG实现）——科研展示图的常见装饰手法，用于分区标题或栏目标题：
```html
<svg width="44" height="155" viewBox="0 0 44 155">
  <text x="22" y="32" text-anchor="middle" font-size="28" font-weight="900"
    fill="none" stroke="#C2185B" stroke-width="0.7"
    font-family="Microsoft YaHei,PingFang SC,sans-serif">标</text>
  <text x="22" y="68" ...>题</text>
</svg>
```
- **关键参数**：`fill="none"` + `stroke` + `stroke-width`
- **stroke-width 必须控制在 0.6-0.8**，过粗（≥1.2）会导致笔画间隙被填满，字变模糊不清
- **stroke 颜色必须足够深**（如 `#7B1FA2` 或 `#C2185B`），浅色描边（如 `#ccc`）在白色/浅灰背景上几乎不可见
- 字号 26-30 适合分区标题，字号 22-26 适合栏目标题
- **渲染后必须检查空心字可读性**：在截图中缩放到实际显示大小，如果需要凑近看才能辨认，说明字号太小或描边太细
- 字间距（dy）约为字号的 1.2-1.3 倍
- 空心字只用于装饰性标题，正文内容不用

**金黄渐变编号圆**：
```css
.num-circle {
  background: linear-gradient(135deg, #FFD54F, #FFB300);
  border: 3px solid #E65100;
  box-shadow: 0 2px 6px rgba(230,81,0,0.25);
}
```

**左侧粉红竖条装饰**（CSS伪元素）：
```css
.side::before {
  content: '';
  position: absolute;
  left: 6px; top: 0; bottom: 0;
  width: 5px;
  background: linear-gradient(to bottom, #E91E63, #F48FB1);
  border-radius: 3px;
}
```

**深色渐变横幅**（白字，强阴影）——用于一级标题/核心发现：
```css
.banner {
  background: linear-gradient(135deg, #7B1FA2 0%, #9C27B0 40%, #8E24AA 100%);
  color: #fff;
  box-shadow: 0 4px 14px rgba(123,31,162,0.3);
}
```

**悬浮标题胶囊**（深色底白字，浮在卡片顶部）：
```css
.col-card { padding: 30px 12px 14px; position: relative; }
.ct {
  position: absolute;
  top: -4px;  /* 不能太高（-16px会遮挡），保持在卡片顶边附近 */
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, #5C6BC0, #7986CB);
  color: #fff;
  white-space: nowrap;
}
```

**带左竖条的标题框**（蓝色/棕色两种风格）：
```html
<div class="titled-box">
  <div class="bar bar-blue"></div>  <!-- 5-6px宽竖条 -->
  <div class="tb-inner tb-blue">智能表面</div>
</div>
```
- 蓝色系：`bar #5C6BC0`, `bg #E8EAF6`, `text #283593`, `border #9FA8DA`
- 棕色系：`bar #8D6E63`, `bg #EFEBE9`, `text #4E342E`, `border #BCAAA4`
- 粉色系（强调）：`bg #FCE4EC`, `text #C2185B`, `border #F48FB1`

**箭头形五边形框**（SVG polygon）——用于流程串联：
```html
<div class="af">
  <svg viewBox="0 0 100 54" preserveAspectRatio="none">
    <!-- 第一个框（无左缺口） -->
    <polygon points="0,2 88,2 99,27 88,52 0,52" fill="#f5f2ee" stroke="#ccc"/>
    <!-- 后续框（有左缺口） -->
    <polygon points="2,2 88,2 99,27 88,52 2,52 13,27" fill="#f0ede6" stroke="#ccc"/>
  </svg>
  <div class="txt">文字内容</div>
</div>
```

**渐变箭头流**（底部总结流程）——用 SVG polygon + linearGradient：
- 粉→蓝→紫渐变，每段有尖角箭头过渡
- 第一段：右侧尖角，左侧平
- 后续段：左右均有尖角/缺口

**流水线圆形节点**：
- 圆形带粉紫渐变：`background: linear-gradient(145deg, #F0E8F5, #E8DDF0)`
- 边框紫色：`border: 2.5px solid #8E6CA8`
- 背景长条：在圆形节点后面加一条渐变长条（opacity 0.25）增加连贯感

**竖排多列内容**（如"卫星遥感/航空遥感/农业遥感"）——**必须用 CSS grid 对齐**：
```css
.tag-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 4px 16px;
  text-align: center;
}
```
禁止用 flex + 自由文字排列——会导致列不对齐。
