---
name: source-reading-html-doc
description: |
  系统阅读代码仓库并产出一份可归档的 HTML 设计/实现讲解文档。适用于「读源码写文档」
  「项目架构详解」「设计实现讲解」「生成 HTML 技术长文」「按某设计规范重绘 HTML」等任务。
  核心要求：结论带 file:line 证据、图示使用内联 SVG（禁止 ASCII 图）、HTML 可验证、
  旧版本保留、必要时按指定视觉语言重绘。
argument-hint: [项目路径 | 主题 | 设计规范文件]
user-invocable: true
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# 源码阅读 → HTML 设计实现文档

## 何时使用

- 用户要求“全面/系统阅读某个项目的源码，写一份设计实现讲解文档”。
- 用户要求产出 HTML 技术长文、源码走读页、架构说明页。
- 用户给出一份设计规范（design philosophy / 视觉语言），要求按它重绘已有 HTML。
- 需要在 Obsidian 知识库中保存一份可长期归档、可打印的技术文档。

不适用：只要求解释一个函数、只改一个小 bug、只需要 Markdown 速记。此时直接回答，不要套用长文档流程。

## 核心原则

1. **证据优先**：每个关键结论后面给 `文件:行号`。行号必须从源码重新确认，不要凭印象。
2. **先骨架后血肉**：先建立“事件如何从内核/入口走到业务回调”的主链路，再补细节。
3. **区分事实与解释**：代码事实、设计意图、个人推断要分开写；FIXME / TODO 要保留。
4. **图只示意**：图承担结构与流向，文字承担必要标注；禁止 ASCII 图。
5. **旧版本不覆盖**：重绘/重构文档时创建新文件，旧文件原样保留，并在新旧文件之间互链。
6. **可验证**：写完必须做 HTML 结构校验、锚点校验、关键图渲染检查。

## 工作流

### Phase 0：确认交付边界

先确认（能从上下文推断就不要追问）：

- 目标项目路径、语言/构建系统、版本（当前工作区快照）。
- 文档语言（默认中文）、受众（初学者 / 有经验工程师）、深度（概览 / 逐层拆解）。
- 输出格式（HTML）与保存位置（Obsidian 知识库具体目录）。
- 是否需要保留旧版；是否需要在旧版基础上套用某设计规范。
- 是否允许外部依赖（MathJax CDN 等）。默认允许 MathJax，图示全部内联。

### Phase 1：代码侦察

按以下顺序建立地图，避免一开始陷入细节：

1. 目录树：`find <root> -maxdepth 2 -type d`。
2. 构建与说明：`README`、`CMakeLists.txt` / `BUILD`、`package.json`、`ChangeLog`。
3. 核心头文件：先读 public header，理解类边界与所有权。
4. 核心实现：主循环、事件分发、资源生命周期、数据面、定时/日志。
5. tests / examples：验证真实调用方式，避免只按头文件想象用法。
6. 全局搜索关键常量与标记：`EPOLLET`、`FIXME`、`TODO`、`assert`、`shared_from_this`、`weak_ptr`。

产出：一张“文件 → 职责 → 先看什么”的表，作为文档的代码地图章节。

### Phase 2：建立证据地图

为每个准备写进文档的结论记录：

```text
结论：跨线程 send 会把写操作投递回 loop
证据：muduo/net/TcpConnection.cc:96-108
限定：入口读 state_ 仍有 FIXME 标注的竞争（TcpConnection.h:136）
```

要求：

- 行号用 `nl -ba file | sed -n 'a,bp'` 或 Read 的 offset/limit 重新确认。
- 引用范围尽量小（函数级或代码块级），不要用“整个文件”当证据。
- 对“没有发生的事”（例如“没有设置 EPOLLET”）用全局搜索证明，不要凭感觉。
- 对推断性结论加“设计上/通常/这意味着”等限定词。

### Phase 3：提炼文档主线

推荐结构（可按项目调整，但保持“从整体到局部再到取舍”）：

1. 全局图景：一句话定义 + 核心公式/关键词 + 分层图。
2. 代码地图与构建方式：目录职责、平台约束、编译选项。
3. 核心抽象：Reactor / 调度器 / 事件源三件套。
4. 主循环：线程归属、poll → dispatch → pending 任务。
5. 事件注册与收集：Channel / Poller / 多路复用实现。
6. 连接生命周期：accept → 建立 → 读写 → 关闭 → 销毁。
7. 数据面：Buffer / 编解码 / 背压 / 半关闭。
8. 时间与日志：定时器、异步日志、落盘策略。
9. 基础库：线程、锁、条件变量、时间。
10. 协议层：HTTP / RPC / 监控等上层示例。
11. 设计取舍与已知约束：FIXME、线程安全、平台绑定、性能边界。
12. 最小示例与速查：从 main 到核心系统调用的完整链路 + 类职责表 + 阅读顺序。
13. 附录：关键源码坐标汇总、术语表。

### Phase 4：画图

优先内联 SVG。禁止 ASCII 图。

#### 图形家族（选 8–13 张，保持统一语言）

- 分层架构图：应用 / 服务 / 核心 / 系统调用 / 基础库。
- 核心类关系图：owns（实线）/ uses（虚线），标基数。
- 主循环流程图：poll → dispatch → pending → 下一轮。
- 跨线程时序图：业务线程 / loop 线程 / 内核 fd 三条生命线。
- 状态机：连接状态、epoll index 三态、HTTP 解析状态。
- 线程模型图：main reactor + N 个 IO reactor + 连接归属。
- 数据布局图：Buffer 的 prependable/readable/writable + readv。
- 写路径图：直写 / 缓冲 / 可写事件补写 / 高水位 / 半关闭。
- 定时器结构图：timerfd + 有序集合 + cancel 集合。
- 日志双缓冲图：前端 current/next + 后端 swap + LogFile。
- 关闭接力时序图：IO 线程回调 → main 删表 → IO 销毁。

#### SVG 工程规范

- 每个 `<svg>` 同时给 `viewBox`、`width`、`height`，例如：
  `<svg viewBox="0 0 1000 640" width="1000" height="640">`。
- CSS 里不要给 `figure svg` 设 `height:auto`；老渲染器会把高度压成 0。
  用 `width:100%` + 固有宽高比即可。
- SVG 的 fill/stroke 用**字面十六进制**，不要在 SVG class 里用 `var(--x)`；
  部分渲染器（包括 wkhtmltoimage 的 QtWebKit）不解析 SVG 内的 CSS 变量，会渲染成黑块。
- marker 定义一次放在隐藏 `<svg><defs>` 中，箭头用 `marker-end="url(#arw)"`。
- 线宽只用 3 档（0.5 / 1 / 1.2~1.5）；灰阶控制在 5 级左右。
- 文字要留边距：标签不要压在箭头上；长标签用两行 `<tspan>` 或换行。
- 图的编号写在 `figure` 的 `data-fig` 或 `<figcaption>` 中，正文里用 `FIG. 0x` 引用。

### Phase 5：写 HTML

#### 基本要求

- 单个自包含 HTML；CSS 内联；除 MathJax CDN 外尽量无外部依赖。
- 响应式：宽屏侧边目录，窄屏单栏；表格/图可横向滚动。
- 可打印：`@media print` 隐藏目录/浮钮，避免图与表格跨页断裂。
- 公式用 LaTeX：行内 `$...$`，独立 `$$...$$`；引入 MathJax 并配置
  `skipHtmlTags: ['script','noscript','style','textarea','pre','code']`。
- 代码块用 `<pre><code>`，必须有 `white-space: pre` 或 `pre-wrap`；
  HTML 内的 `<`、`&` 必须转义为 `&lt;`、`&amp;`。
- 正文对比度满足 WCAG AA；不要用发光、重阴影、深色大面积背景（除非设计规范要求）。

#### 推荐页面骨架

```html
<header class="sheet-head">图号 / 标题 / 副标题 / 元信息表</header>
<div class="layout">
  <nav class="toc">编号目录 + 版本说明</nav>
  <main>
    <section id="s0">...</section>
    ...
  </main>
</div>
<footer>来源、版本、许可、姊妹文档链接</footer>
```

每个 section 用 `SHEET 0x` / `FIG. 0x` 编号；每个图用 `FIG. 0x / NAME`。

### Phase 6：验证

#### 6.1 HTML 结构

用 Python 的 `HTMLParser` 检查标签闭合、意外结束标签：

```python
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]; self.errors=[]
        self.void={'area','base','br','col','embed','hr','img','input','link',
                   'meta','param','source','track','wbr','path','rect','line',
                   'circle','polygon','polyline','ellipse','use','stop','marker'}
    def handle_starttag(self,t,a):
        if t not in self.void: self.stack.append(t)
    def handle_endtag(self,t):
        if t in self.void: return
        if not self.stack: self.errors.append(('unexpected',t,self.getpos())); return
        if self.stack[-1]==t: self.stack.pop()
        else:
            self.errors.append(('mismatch',t,self.getpos(),self.stack[-4:]))
            if t in self.stack:
                while self.stack and self.stack[-1]!=t: self.stack.pop()
                if self.stack: self.stack.pop()
p=P(); p.feed(open('doc.html',encoding='utf-8').read())
print(p.stack, p.errors)
```

目标：`stack == []` 且 `errors == []`。

#### 6.2 其他静态检查

- 原始 `&`：搜索 `&(?![a-zA-Z]+;|#\d+;|#x[0-9a-fA-F]+;)`，应为 0。
- 锚点：所有 `href="#id"` 都能在 `id="..."` 中找到。
- 代码块：每个 `<pre>` 都有 `white-space: pre`/`pre-wrap`。
- 旧文件：确认未被覆盖，mtime/大小未变。

#### 6.3 渲染检查

本机有 `wkhtmltoimage` 时，用它做降级渲染检查：

```bash
wkhtmltoimage --enable-local-file-access --width 1400 \
  --crop-x 0 --crop-y 0 --crop-w 1400 --crop-h 2300 \
  --quality 85 "doc.html" /tmp/doc_top.png
```

重点看：

- SVG 里的矩形是否变成**黑块**（CSS 变量/类未生效）。
- SVG 是否高度为 0（缺少 width/height 或 `height:auto`）。
- 长标签是否被裁切、箭头是否穿过文字。
- 代码块是否为浅底深字（如果是 blueprint 风格）。
- 目录编号是否连续、章节号是否与正文一致。

`wkhtmltoimage` 是老 QtWebKit：不支持 CSS Grid、flex gap、部分 CSS 变量。
它只能验证“降级可读性”，不能代表现代 Chromium 的最终布局。
现代浏览器中应确认 Grid/Flex 布局生效。

### Phase 7：保存到 Obsidian

- 文件保存到用户指定的知识库目录；没有指定时，按主题放到对应目录
  （C++ 源码类通常放 `6.编程语言/C++/`）。
- **重绘/重构时不要覆盖旧文件**：新文件名加风格后缀，例如
  `... · 日光图纸版.html`；旧文件保持原样。
- 新版与旧版互相链接：
  - 新版开头/结尾给出 `完整长文：<旧文件名>`。
  - 如需在旧版加入口，先征得用户同意，避免改动归档文件。
- 在该环境中，Obsidian 库目录可能禁止 Bash 的 `cp` / `python open(...,'w')` /
  `mkdir`（sandbox `Operation not permitted`）。**不要绕过沙箱**；使用
  `Write` 创建文件、`Edit` 追加/修改。若父目录不存在，先尝试 Write 直接创建
  （Write 工具通常能创建父目录）；仍失败则请用户创建目录，不要用 sudo 或提权。

## 视觉规范迁移（design philosophy → CSS）

当用户给出一份设计规范文件：

1. 先完整读规范，提取 5–8 个“不可违背”的特征：
   - 底色/材质（纸面、深色、网格、噪点）
   - 字体（衬线标题、等宽图号、正文 sans）
   - 色彩（主色、辅助色、禁用色；面积比例）
   - 线条（线宽档位、圆角、阴影）
   - 留白与版式（页边距、栏宽、图框）
   - 动效（是否允许、周期、曲线、reduced-motion）
   - 打印行为
2. 把特征翻译成 CSS tokens（`:root` 变量）与 3–5 条版式规则。
3. 如果是在旧 HTML 上重绘：
   - 优先“新增 override `<style>`”而不是重写整个旧 `<style>`；
   - 但要检查旧规则里的硬编码颜色、深色 hero、深色代码块、SVG 内联 style；
   - SVG 的 class 颜色要改成字面值，避免旧渲染器黑块。
4. 如果旧文档结构不适合新视觉（例如深色 hero、圆角卡片、发光阴影），
   宁可新建一份重排版，不要为了“保留全部内容”而牺牲整体语言一致性。
   新版可以更克制、更短，但要保留核心结论与代码坐标，并链接完整长文。

### 本会话案例：日光图纸 / DAYLIGHT BLUEPRINT

规范关键词：温白纸面 `#F7F4ED`、石墨辅助线、普鲁士蓝 `#1F4E79`、
深青 `#2A6F6A`、赭石 `#A66A1E`、衬线大标题、等宽图号、线宽 0.5/1/1.5、
无深色底、无发光、可打印、动效克制。

落地方式：

- `body` 用纸色 + 极淡 32px 网格；
- 标题 `Songti SC` / `Noto Serif CJK SC`，图号/标签/表头用 mono；
- 卡片改为 1px 直角边框，无阴影；代码块浅纸底、石墨左边线；
- SVG class 全部用字面 hex，避免 `var()`；
- 图号用 `FIG. 01`，章节用 `SHEET 00`，顶部 title block 用 mono；
- 旧长文保留，新版命名 `... · 日光图纸版.html` 并链接旧文。

## 常见坑清单

- **Bash 写 Obsidian 库被拒绝**：`cp`/`mkdir`/Python 写文件报
  `Operation not permitted`。用 Write/Edit；不要尝试 sudo、symlink 绕过。
- **SVG 黑块**：`fill: var(--color)` 在 QtWebKit 的 SVG 中不生效，默认黑色。
  改为字面 `fill:#E9F0F5`。
- **SVG 高度 0**：`figure svg{height:auto}` + 无 `width/height` 属性。
  加 `width`/`height` 并去掉 `height:auto`。
- **代码块折成一行**：自定义 `div` 没设 `white-space: pre-wrap`；统一用 `<pre>`。
- **HTML 结构错误**：多一个 `</div>`，浏览器仍能显示，但校验会报错；
  用 HTMLParser 检查。
- **公式不渲染**：MathJax CDN 离线/被 CSP 拦截；保留 LaTeX 源码并在页脚说明。
- **行号漂移**：引用前用 `nl -ba` 复核；把“范围”控制在函数级。
- **过度断言**：把 FIXME、平台限制、性能取舍写成“缺陷”或“保证”，会失真。
  用“代码事实 / 设计取舍 / 已知边界”区分。
- **旧版被覆盖**：重绘前先确认文件名策略；不要用 Write 直接覆盖旧文件。

## 验收清单

- [ ] 文档有明确主线：整体架构 → 主循环 → 生命周期 → 数据面 → 时间/日志 → 取舍。
- [ ] 关键结论至少有一个 `file:line` 证据；推断性结论有语气限定。
- [ ] 至少 8 张图，全部内联 SVG；无 ASCII 图；图有编号与 caption。
- [ ] 每张 SVG 有 `viewBox` + `width` + `height`；class 颜色为字面 hex。
- [ ] HTMLParser 校验 0 错误；无原始 `&`；锚点全命中。
- [ ] `pre` 代码块有 `white-space: pre`/`pre-wrap`；`<`、`&` 已转义。
- [ ] 移动端单栏可读；打印样式隐藏目录/浮钮；对比度达标。
- [ ] 旧文件未改动；新版文件名含风格后缀；新旧互链。
- [ ] 若套用设计规范：逐条核对底色、字体、三色、线宽、留白、动效、打印。

## 可复用命令

```bash
# 目录树
find <root> -maxdepth 2 -type d | sort

# 精确行号
nl -ba <file> | sed -n '100,180p'

# 关键标记全局搜索
rg -n "EPOLLET|FIXME|TODO|shared_from_this|weak_ptr" <root>

# 原始 & 检查
python3 - <<'PY'
import re
s=open('doc.html',encoding='utf-8').read()
print(len(re.findall(r'&(?![a-zA-Z]+;|#\d+;|#x[0-9a-fA-F]+;)',s)))
PY

# 渲染检查
wkhtmltoimage --enable-local-file-access --width 1400 \
  --crop-x 0 --crop-y 0 --crop-w 1400 --crop-h 2300 \
  --quality 85 "doc.html" /tmp/doc_top.png
```

## 交付话术模板

> 已生成 `<新文件路径>`，旧文件 `<旧文件路径>` 保持原样。
> 新版包含 `<N>` 个章节、`<M>` 张内联 SVG 图；关键结论均标注 `文件:行号`。
> 如采用新视觉规范，简述底色、字体、三色、线宽与打印策略。
> 如新版是精简重排，明确说明“完整长文仍保留在旧文件”，不要暗示内容完全一致。
