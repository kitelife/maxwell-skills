---
name: explain-diff-html
description: |
  代码变更富交互解释页生成。当用户提供 diff、分支、PR 或要求「解释这次改动」
  「explain diff」「讲解这个 PR」「生成变更说明页」时自动触发。
  用于产出包含背景、直觉、代码走读、自测问答的自包含交互式 HTML 长页。
  视觉统一采用「日光图纸 / DAYLIGHT BLUEPRINT」规范
  （`references/design-philosophy-daylight-blueprint.md`）。
argument-hint: [diff 范围 | 分支 | PR 标识]
user-invocable: true
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# 代码变更富交互解释（Explain Diff HTML）

## 设计理念

为指定的代码变更（diff / 分支 / PR）生成一份富交互、图文并茂的交互式解释长页，
单个自包含 HTML 文件（内联 CSS 与 JavaScript），帮助读者真正理解改动的
背景、动机与本质，而不仅仅是逐行读 diff。

写作风格：以 Martin Kleppmann 式的清晰与流畅行文，经典技术写作风格，
章节之间过渡自然、引人入胜。

视觉风格：日光图纸 / DAYLIGHT BLUEPRINT——温白纸面、石墨辅助线、
衬线大标题配等宽图号、普鲁士蓝/深青/赭石三色点缀，可读、可打印、可归档。

## 页面结构（五大章节，按序）

1. **Background（背景）**
   - 解释与本次变更相关的现有系统（需要广泛探索周边代码）。
   - 读者背景未知，因此先写一份面向初学者的深入背景（熟悉的读者可跳过），
     再写与本次变更直接相关的、更聚焦的背景。
2. **Intuition（直觉）**
   - 解释本次变更的核心直觉，重在本质而非全部细节。
   - 使用玩具数据（toy data）的具体例子；大量使用图示。
3. **Code（代码走读）**
   - 对改动做高层次走读，按可理解的维度分组/排序，不逐行平铺。
4. **Performance（性能优化建议）**
   - 基于对改动及周边代码的理解，给出性能优化方面的设计实现建议。
   - 每条建议需结合实际代码路径（引用文件与函数），分析当前实现的
     复杂度/分配/拷贝等开销来源，并给出具体可落地的改法（含示例代码）。
   - 按预估收益排序，并标注改动风险；不确定收益的建议注明验证方式
     （如先看监控指标）。
   - 若变更确实无性能优化空间，可简短说明原因，不强行凑数。
5. **Quiz（自测问答）**
   - 出 5 道考查本 PR 知识点的选择题，中等难度：
     需要真正理解 PR 实质才能答对，但不搞刁钻的坑。
   - 以交互式选择题呈现：点击选项后立即判定对错并给出反馈说明，
     帮助读者确认自己是否真的理解了。

页面顶部提供目录（Table of Contents），整体为一篇长页（不用 Tab 做顶层结构）。

## 视觉规范：日光图纸 / DAYLIGHT BLUEPRINT

生成 HTML 前**必须**完整阅读 skill 目录下的规范文件：
`references/design-philosophy-daylight-blueprint.md`
（源文件在 `~/Documents/面试/`，此处为随 skill 分发的副本，以副本为准）。
核心是把页面当作一张可校对、可批注、可存档的工程图纸来排版，
而不是常规的深色技术博客或彩色卡片堆叠。

不可违背的 7 条特征：

1. **纸面底座**：`#F7F4ED` 温白纸色，全局背景；叠加极淡 32px 网格
   （石墨辅助线，透明度约 0.04，必须比正文淡，只在需要对齐时被看见）。
2. **油墨而非光**：禁止深色大面积背景、辉光、渐变光斑、彩色阴影。
3. **三色克制**：普鲁士蓝 `#1F4E79`（主强调）、深青 `#2A6F6A`
   （正确/响应）、赭石 `#A66A1E`（转移/警示）。只用于细线、小色块、
   极小面积点缀；大面积永远是纸与墨。
4. **字体分工**：大标题用衬线（`Songti SC` / `Noto Serif CJK SC`），
   图号、章节号、标签、表头、元数据用等宽，正文用可读的无衬线或宋体。
5. **线宽只有三档**：0.5 / 1 / 1.5px；灰阶只有五级；直角，无圆角卡片，
   无投影；卡片一律 `1px solid` 石墨边。
6. **动效即说明**：只在解释「运动/数据流」时出现，线性或缓出，
   周期 2s / 5s，禁止呼吸、闪烁、弹跳；尊重 `prefers-reduced-motion`。
7. **可打印**：关闭动效后仍是完整可读图纸；打印时隐藏目录浮钮，
   保留全部正文与图注。

建议的 CSS tokens（直接内联到 `<style>`，按需精简）：

```css
:root{
  --paper:#F7F4ED;
  --paper-2:#F2EEE4;
  --ink:#23211C;
  --ink-2:#4A463D;
  --ink-3:#8A8478;
  --grid:rgba(35,33,28,.045);
  --rule:#C9C2B2;
  --rule-soft:#DED7C7;
  --prussian:#1F4E79;
  --teal:#2A6F6A;
  --ochre:#A66A1E;
  --line-hair:.5px;
  --line:1px;
  --line-bold:1.5px;
  --serif:"Songti SC","Noto Serif CJK SC",Georgia,serif;
  --sans:-apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;
  --mono:"SF Mono","JetBrains Mono",ui-monospace,monospace;
}
body{
  background:
    linear-gradient(var(--grid) 1px,transparent 1px) 0 0/32px 32px,
    linear-gradient(90deg,var(--grid) 1px,transparent 1px) 0 0/32px 32px,
    var(--paper);
  color:var(--ink);
  font-family:var(--sans);
}
```

版式规则：

- 顶部 title block：等宽 `SHEET 00 · <主题>` + 衬线大标题 + 一行等宽元数据
  （变更范围、分支/PR、日期、版次），用 1px 上下套准线分隔。
- 章节标题左侧标 `SHEET 01`…`SHEET 05`，旁注图号/版次，像图纸图签。
- 卡片、目录、callout 全部直角 1px 边；标题区可用 0.5px 细线分隔。
- 代码块：浅纸底 `#F2EEE4`，石墨左侧 1.5px 竖线，无圆角、无阴影。
- callout 用左侧色条（普鲁士蓝=定义/直觉，深青=正确/推荐，赭石=边界/风险），
  底色为纸色微调，不用饱和填充色。
- 交互（目录高亮、Quiz 判定）也用三色：选中/正确深青，错误赭石，
  不使用荧光绿/正红。
- 表格用 0.5px 横线，表头 mono，大写小字号，无斑马纹。

## 图示规范

- 选少数几个「图示家族」，在全篇复用来解释不同场景，理想情况：
  - 极简版 UI 示意图：解释 UI 类改动时展示用户所见界面。
  - 系统组件图：展示组件间数据流/通信，必须带上示例数据！
- 禁止 ASCII 图。优先内联 SVG（`viewBox` + 显式 `width`/`height`，
  颜色用字面 hex，禁止在 SVG 内用 `var()`，避免黑块）；
  简单结构可用 HTML 盒子 + 1px 边框表达。
- 图必须有编号与图注（`FIG. 01 · ...`，mono 小字），可加侧边标注线。
- 关键概念/定义、重要边界情况等使用 callout（醒目提示框）呈现，
  callout 走上方三色/直线规范，不用大色块填充。

## 代码块规范（重要）

- 代码块一律使用 `<pre>` 标签（浅纸底、石墨左边线，直角无阴影）。
- 若使用自定义样式 div 替代，其 CSS **必须**包含 `white-space: pre-wrap`，
  否则浏览器会把所有换行折叠成一行。
- 保存文件前，逐个扫描 HTML 源码中的代码块，
  确认其 CSS 含 `white-space: pre` 或 `pre-wrap`。

## 输出与命名

- 输出单个自包含 HTML 文件（内联 CSS + JavaScript，无外部依赖）。
- 基础响应式样式，手机上可正常浏览。
- 必须包含 `@media print` 与 `@media (prefers-reduced-motion: reduce)` 样式，
  保证打印与关闭动效后仍是一张完整可读的图纸。
- 文件统一保存到 Obsidian 知识库目录：
  `/Users/xiayf/Documents/obsidian/1.工作/TEMU/代码变更分析/`
  （该目录已在 git 忽略范围或按知识库惯例管理，无需担心污染目标代码仓库。）
- 文件名以当天日期开头，格式 `YYYY-MM-DD <主题> 变更解读.html`，
  与目录下既有文件命名保持一致，日期用 `date +%Y-%m-%d` 获取。
  例如：`2026-01-12 tsr-aios feature-table-join 分支变更解读.html`。

## 工作流程

1. **确定变更范围**：从用户参数（diff / 分支 / PR）或当前 git 变更中确定要解释的改动
   （`git diff`、`git log`、`git show` 等）。
2. **读取视觉规范**：完整阅读 `references/design-philosophy-daylight-blueprint.md`，
   把纸色、字体、三色、线宽、留白、动效、打印要求落成 CSS tokens。
3. **探索周边代码**：广泛阅读相关模块，为 Background 章节积累素材。
4. **提炼直觉**：总结核心思路，准备玩具数据示例与图示家族。
5. **生成 HTML**：按五大章节 + 目录 + 交互式 Quiz + 日光图纸视觉规范
   生成单文件 HTML，保存到 Obsidian 知识库的「代码变更分析」目录并按日期命名。
6. **质量检查**（下方清单）核对后，告知用户 HTML 文件路径。

## 质量检查

生成后必须逐项核对：

- [ ] 五大章节齐全（Background / Intuition / Code / Performance / Quiz），顶部有目录
- [ ] Performance 章节给出结合代码路径的优化建议，按收益排序并标注风险
- [ ] Quiz 为 5 道交互式选择题，点击后有对错判定与反馈
- [ ] 图示无 ASCII 图；SVG 有 `viewBox`+显式宽高，颜色为字面 hex；系统图含示例数据
- [ ] 逐个检查代码块：`<pre>` 标签，或自定义 div 含 `white-space: pre-wrap`
- [ ] 关键概念/边界情况使用了 callout
- [ ] 单文件自包含（CSS/JS 内联，无外部资源引用），响应式可看
- [ ] 日光图纸规范：纸色 `#F7F4ED` + 淡网格；无深色底/辉光/渐变光斑/圆角阴影
- [ ] 日光图纸规范：三色仅作细线与小面积点缀；标题衬线、图号/标签等宽
- [ ] 日光图纸规范：线宽仅 0.5/1/1.5；直角卡片；灰色不超过五级
- [ ] 日光图纸规范：动效克制（线性/缓出、2s/5s），支持 `prefers-reduced-motion`
- [ ] 日光图纸规范：打印样式隐藏目录/浮钮，正文与图注完整可读
- [ ] 文件保存于 `1.工作/TEMU/代码变更分析/`，文件名以 `YYYY-MM-DD` 开头
