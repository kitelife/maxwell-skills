# maxwell-skills

个人 Claude Code skills 合集 —— 面向论文阅读、源码走读、代码变更讲解、技术翻译与知识卡片生成等场景的可复用技能包。

## 什么是 Skill

Skill 是 Claude Code 的可插拔能力单元：每个 skill 是一个目录，核心是一份 `SKILL.md`（含元信息 frontmatter + 工作流程指令），可选附带脚本与参考文档。当用户请求匹配 skill 的描述时，Claude 会自动加载并按其中的流程执行；也可以通过 `/skill-name` 显式调用。

## 技能一览

| 技能 | 触发方式 | 功能 |
| --- | --- | --- |
| [`en-to-cn-translate`](./en-to-cn-translate/SKILL.md) | `/en-to-cn-translate <文件路径 \| URL> [翻译标题]` | 将英文技术文章、博客、论文翻译为高质量中文版本 |
| [`explain-diff-html`](./explain-diff-html/SKILL.md) | `/explain-diff-html [diff 范围 \| 分支 \| PR]` | 为代码变更生成富交互 HTML 解释长页（背景、直觉、代码走读、自测问答） |
| [`gen-compile-commands`](./gen-compile-commands/SKILL.md) | 「生成 compile_commands.json」「配置 clangd」 | 为任意 C/C++ 项目生成或修复编译数据库，覆盖 Bazel / CMake / Meson / Make / 裸源码树 |
| [`paper-reading`](./paper-reading/SKILL.md) | `/paper-reading [论文链接 \| PDF \| 标题]` | 论文精读助手：提取核心信息、生成结构化笔记、关联已有知识 |
| [`qa-card`](./qa-card/SKILL.md) | `/qa-card [主题 \| 主题: light\|dark]` | 将当前会话的问答提炼为简约编辑风分享卡片（自包含 HTML） |
| [`source-reading-html-doc`](./source-reading-html-doc/SKILL.md) | `/source-reading-html-doc [项目路径 \| 主题 \| 设计规范]` | 系统阅读代码仓库，产出带 `file:line` 证据与内联 SVG 图示的可归档 HTML 设计文档 |

## 各技能详情

### en-to-cn-translate —— 英文文章英译中

输入本地 Markdown、URL 网页或 PDF，输出高质量中文译文。支持多种获取方式（`Read` / `WebFetch` / `pdftotext`），并保留原文结构与术语准确性。

### explain-diff-html —— 代码变更富交互解释页

针对 diff、分支或 PR，产出**单个自包含 HTML 文件**（内联 CSS 与 JavaScript），帮助读者理解改动的背景与本质，而非逐行读 diff。视觉统一采用「日光图纸 / DAYLIGHT BLUEPRINT」设计规范（见 [`explain-diff-html/references/design-philosophy-daylight-blueprint.md`](./explain-diff-html/references/design-philosophy-daylight-blueprint.md)）。

### gen-compile-commands —— 编译数据库生成

为任意项目生成或修复 `compile_commands.json`（clangd / IDE 编译数据库）。核心原则：

- 优先使用构建系统原生能力，失败才回退到源码树合成，并如实说明降级原因
- 不伪造路径，产出必须是合法 JSON 且每条命令可执行
- 生成后强制校验：JSON 合法性、条目数、路径存在性、抽样 `-fsyntax-only`
- 处理离线 bazelisk、沙箱 output_user_root、内网 registry 代理 407 等失败场景

附带辅助脚本：

- [`gen-compile-commands/scripts/aquery_to_compile_commands.py`](./gen-compile-commands/scripts/aquery_to_compile_commands.py) —— 从 Bazel aquery 输出转换为 compile_commands.json
- [`gen-compile-commands/scripts/synth_from_sources.py`](./gen-compile-commands/scripts/synth_from_sources.py) —— 构建系统不可用时按源码树合成数据库

### paper-reading —— 论文阅读助手

输入论文链接、PDF 或标题，按「获取内容 → 提取核心信息 → 生成结构化笔记 → 关联已有知识」的流程辅助精读，适合沉淀可长期保存的论文笔记。

### qa-card —— 问答分享卡片

将当前 agent 会话中的问答内容提炼为一张美观简约的卡片：

- 简约编辑风：大标题 + 编号要点 + 单一强调色，大量留白
- 卡片宽度固定 800px，高度自适应（目标 800–1600px）
- 输出单个自包含 HTML，浏览器 / Obsidian 直接打开即为成品
- 支持 light / dark 主题

### source-reading-html-doc —— 源码阅读 → HTML 设计文档

系统阅读代码仓库，产出可归档的 HTML 设计/实现讲解文档。核心要求：

- 结论带 `file:line` 证据
- 图示使用内联 SVG（禁止 ASCII 图）
- HTML 可验证、旧版本保留
- 支持按指定视觉语言（design philosophy）重绘已有文档

适合在 Obsidian 知识库中保存可长期归档、可打印的技术长文。

## 安装 / 使用

将本仓库（或其中某个 skill 目录）放入 Claude Code 的 skills 目录即可被发现：

```bash
# 全局安装（所有项目可用）
cp -r maxwell-skills/* ~/.claude/skills/

# 或仅对某个项目安装
cp -r maxwell-skills/* <你的项目>/.claude/skills/
```

安装后在 Claude Code 中直接用 `/skill-name` 调用，或在自然语言请求中描述需求，匹配到 skill 描述时会自动触发。

## 目录结构

```
maxwell-skills/
├── en-to-cn-translate/
│   └── SKILL.md
├── explain-diff-html/
│   ├── SKILL.md
│   └── references/
│       └── design-philosophy-daylight-blueprint.md
├── gen-compile-commands/
│   ├── SKILL.md
│   └── scripts/
│       ├── aquery_to_compile_commands.py
│       └── synth_from_sources.py
├── paper-reading/
│   └── SKILL.md
├── qa-card/
│   └── SKILL.md
└── source-reading-html-doc/
    └── SKILL.md
```

## Skill 编写规范（供扩展参考）

每个 skill 目录包含一份 `SKILL.md`，frontmatter 提供元信息：

```yaml
---
name: skill-name                # 技能名，对应 /skill-name
description: |                  # 触发条件描述（用于自动匹配）
  ……
argument-hint: <参数提示>
user-invocable: true            # 是否可显式调用
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---
```

正文部分定义工作流程、铁律（硬性约束）与输出规范。
