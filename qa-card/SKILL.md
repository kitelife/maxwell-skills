---
name: qa-card
description: |
  问答分享卡片生成。当用户要求「生成卡片」「问答卡片」「分享卡片」「做成卡片」
  「生成分享图」「qa card」时自动触发。
  用于将当前 agent session 中的问答内容提炼为一张美观简约的卡片，
  输出自包含 HTML 卡片。
argument-hint: [问题主题 | 主题: light|dark]
user-invocable: true
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# 问答分享卡片生成

## 设计理念

简约编辑风：大标题 + 编号要点 + 单一强调色，大量留白，无多余装饰。
卡片宽度固定 800px，高度随内容自适应（目标高度 800–1600px）。
最终交付物为单个自包含 HTML 文件，浏览器/Obsidian 直接打开即为成品。

**字体约定**：

| 文种 | 字体 | 字体文件 |
|------|------|----------|
| 英文/数字（常规） | Overpass Regular | `~/Library/Fonts/Overpass-Regular.ttf` |
| 英文/数字（半粗） | Overpass SemiBold | `~/Library/Fonts/Overpass-SemiBold.ttf` |
| 英文/数字（粗） | Overpass Bold | `~/Library/Fonts/Overpass-Bold.ttf` |
| 中文（常规） | 华康宋体W7(P)，即 DFPSongW7-GB | `~/Library/Fonts/w7.ttf` |
| 中文（标题/加粗） | 华康标题宋W9(P) | `~/Library/Fonts/w9.ttf` |

HTML 的 font-family 写法：`"Overpass", "华康宋体W7(P)", "DFPSongW7", "DFPSongW7-GB", "PingFang SC", serif`。

**布局写法**：模板统一使用 float、inline-block、hanging indent（负 text-indent），
不使用 CSS 变量、flexbox、grid；照抄模板即可，勿改布局技法。

## 工作流程

1. **提炼内容**：按「内容提炼规则」从 session 问答中提炼三要素：问题、要点、金句
2. **确定主题**：light（默认）或 dark，来自用户参数；未指定则默认 light
3. **生成 HTML**：套用模板 + 按主题替换色值，保存到 `绘图/卡片/<主题> 问答卡片.html`
4. **质量检查**：核对下方清单后，告知用户 HTML 路径

多问答 session：默认针对最近一个（或用户指定的）问答生成一张卡片；
用户想要全部时为每个问答各生成一张，文件名加序号区分。

## 内容提炼规则

| 元素 | 规则 |
|------|------|
| 问题 | 保留用户原意，压缩为一句话标题，≤ 40 字 |
| 要点 | 3–5 条，每条「加粗结论 + 一句解释」，≤ 60 字；各条结构平行 |
| 金句 | 可选，一句话总结整个问答，≤ 30 字；没有就不要硬凑 |
| 日期 | 当天日期，格式 `YYYY.MM.DD`（用 `date +%Y.%m.%d` 获取） |

禁止进入卡片的内容：

- 工具调用过程、命令输出原文、中间推理
- 长代码块（必要的类名/命令/关键词用 `<code>` 行内样式）
- 链接列表、参考资料罗列

排版规范：中英文之间加空格（如 `Rust 的所有权`）。

## 主题色表

模板中所有色值按主题从下表取用，两套主题只改色值不改结构：

| 用途 | light | dark |
|------|-------|------|
| 背景 `--bg` | `#FAFAF8` | `#111113` |
| 主文字 `--ink` | `#1C1C1E` | `#F4F4F5` |
| 正文 `--ink-2` | `#3F3F46` | `#D4D4D8` |
| 次要文字 `--ink-3` | `#8E8E93` | `#71717A` |
| 强调色 `--accent` | `#B45309` | `#F59E0B` |
| 强调底色 `--accent-soft` | `#F0EEE9` | `#1E1E22` |
| 分隔线 `--line` | `#E7E5E4` | `#27272A` |

## HTML 模板

直接替换 `<!-- -->` 标记的占位内容；`data-theme` 仅作标记，
实际色值需按上表写死（`bg/ink/ink-2/ink-3/accent/soft/line` 七处）：

```html
<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<title>card</title>
<style>
  * { margin: 0; padding: 0; }
  body {
    font-family: "Overpass", "华康宋体W7(P)", "DFPSongW7", "DFPSongW7-GB",
                 "PingFang SC", "Hiragino Sans GB", serif;
    background: #FAFAF8;              /* bg */
    color: #1C1C1E;                   /* ink */
    padding: 64px 72px 44px;
    -webkit-font-smoothing: antialiased;
  }
  .meta {
    overflow: hidden;
    font-size: 13px; letter-spacing: 2px; color: #8E8E93;  /* ink-3 */
  }
  .meta .date { float: right; }
  .meta .tag { color: #B45309; font-weight: 600; }         /* accent */
  .question {
    margin-top: 36px; font-size: 30px; line-height: 1.4;
    font-weight: 700; letter-spacing: 0.3px;
  }
  .rule {
    width: 48px; height: 3px; background: #B45309;         /* accent */
    margin: 28px 0 32px;
    -webkit-border-radius: 2px; border-radius: 2px;
  }
  .points { list-style: none; }
  .points li {
    padding-left: 44px; text-indent: -44px;   /* hanging indent */
    margin-bottom: 22px;
    font-size: 16px; line-height: 1.75; color: #3F3F46;    /* ink-2 */
  }
  .points li.last { margin-bottom: 0; }
  .points .num {
    display: inline-block; width: 44px; text-indent: 0;
    font-family: "Overpass", "Helvetica Neue", sans-serif;
    font-size: 14px; font-weight: 600; color: #B45309;     /* accent */
  }
  .points b { color: #1C1C1E; font-weight: 600; }          /* ink */
  code {
    font-family: Menlo, Monaco, monospace; font-size: 14px;
    background: #F0EEE9; padding: 2px 6px;                 /* soft */
    -webkit-border-radius: 4px; border-radius: 4px;
  }
  .takeaway {
    margin-top: 36px; padding: 20px 24px;
    background: #F0EEE9; border-left: 3px solid #B45309;   /* soft / accent */
    font-size: 15px; line-height: 1.7; color: #3F3F46;     /* ink-2 */
  }
  .footer {
    margin-top: 44px; padding-top: 20px;
    border-top: 1px solid #E7E5E4;                         /* line */
    overflow: hidden;
    font-size: 12px; color: #8E8E93; letter-spacing: 0.6px; /* ink-3 */
  }
  .footer .right { float: right; }
</style>
</head>
<body>
  <div class="meta">
    <span class="date"><!-- 日期 --></span>
    <span class="tag">Q&amp;A CARD</span>
  </div>
  <h1 class="question"><!-- 问题标题 --></h1>
  <div class="rule"></div>
  <ul class="points">
    <li><span class="num">01</span><span><b><!-- 要点结论 --></b><!-- 一句解释 --></span></li>
    <li><span class="num">02</span><span><!-- … --></span></li>
    <!-- 03 04 05 …，最后一条 li 加 class="last" -->
  </ul>
  <!-- 可选，无金句则删除整个 div -->
  <div class="takeaway"><!-- 一句话总结 --></div>
  <div class="footer">
    <span>Generated with logoscode</span>
    <span class="right">GLM</span>
  </div>
</body>
</html>
```

## 质量检查

生成后必须逐项核对：

- [ ] HTML 完整（开头 `<!DOCTYPE html>`、结尾 `</html>`），CSS 内联无外部依赖
- [ ] 主题色值已按色表替换（七处：bg/ink/ink-2/ink-3/accent/soft/line）
- [ ] 中英文之间有空格
- [ ] 要点 3–5 条，各条结构平行、长度接近
- [ ] 卡片内无 Markdown 原始语法（`**`、`##`、`- ` 等）
- [ ] 占位注释 `<!-- -->` 全部已替换，无遗留
- [ ] 若内容过长（预计高度超过 1600px），精简要点后再生成
