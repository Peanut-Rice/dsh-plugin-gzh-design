---
name: gzh-design
description: 微信公众号文章排版。把 Markdown / DOCX / 纯文本排成可直接粘贴进公众号编辑器的 HTML，内置六套有结构差异的主题与平台兼容性校验。严格保真：只做排版，不新增引言卡、目录、编号、END、签名等原文没有的内容。触发场景：提到"公众号排版""公众号文章""微信排版"，或要求把文章转成公众号 HTML。不用于生成普通网页/落地页/PPT。
---

# 公众号排版助手

只做一件事：把已有文章排成公众号能直接粘贴的 HTML。不写内容、不做摘要、不加装饰段。

## 内容保真（最高优先级）

输出里的每个字都来自原文：不新增、不删除、不改写、不合并，**保持原文分段、不拆段**。

- **不加**：引言卡、本文看点、目录、章节编号、英文标签、END 线、签名区、点赞引导、数据卡、金句摘录块。
- **只加样式**：字号、行高、段距、对齐、加粗（仅数字与结论，≤5 处）、章节标题形态、装饰性细线与底色。
- **不加下划线、不加浅底、不加高亮**——标哪里是编辑判断，不是排版职责。
- 章节标题用原文的独立短行，一字不改（`结语：` 这类前缀也保留）。
- 原文没有的引用、列表、表格、图片、代码块，一律不造。

完整规则见 `references/fidelity-mode.md`。

## DSH 运行环境

- **资源根**：本文件所在目录（`<SKILL_ROOT>`）。`references/…`、`scripts/…` 都相对它，调用脚本用绝对路径。
- **Python**：用 `python`（Windows 没有 `python3`）。要确定可用的解释器，先调 `load_workspace_dependencies`。
- **产物**：写 `gzh-output/<文章slug>/`，不要写进 `<SKILL_ROOT>`。
- **预览与复制**：`_预览.html` 在侧栏预览里按钮不执行，复制必须用系统浏览器打开。
- **询问用户**：用 `ask_user_question`。

## 工作流

1. **输入归一化**：`.md` 直接用；`.docx` 跑 `python <SKILL_ROOT>/scripts/extract_docx.py 文件.docx`；纯文本按段落与独立短行推断结构，不改字。
2. **选主题**：按题材推荐一套，问一次确认。用户指定就直接用；说"直接排/不用问"就自选并说明理由。
3. **读三份资产**：主题变量表 `references/theme-{标识}.md`、**章节标题变体** `references/heading-signatures.md`、排印基线 `references/typeset-baseline.md`。
4. **解析结构**：标题、段落、引用、列表、表格、图片、代码块。判定文章类型，只用于决定组件，不改内容。
5. **装配**：按基线取字号行高段距，按签名取章节标题，逐段套正文样式。
6. **校验（强制）**：
   ```bash
   python <SKILL_ROOT>/scripts/validate_gzh_html.py <产物.html>
   ```
   ERROR 必须清零；半角标点 WARNING 也要修到 0。
7. **输出**：正文片段写 `gzh-output/<slug>/<文章名>_排版_<主题名>(<标识>).html`，再跑 `python <SKILL_ROOT>/scripts/wrap_preview.py <正文.html>` 生成预览页。告知用户：浏览器打开预览页 → 点复制 → 公众号粘贴。

## 平台红线

- **禁止**：`<style>`/`<script>`/`<div>`、`class`/`id`、`position:fixed|absolute|sticky`、`float`、`@media`、`@keyframes`、`display:grid`、CSS 变量、外部字体。
- **必须**：样式全部内联；每个文字节点用 `<span leaf="">` 包裹；装饰性空元素内部放 `<span leaf=""><br></span>`。
- **不要**：把 `font-size` 打在 `<strong>` 上；同一个 `<p>` 里混多种字号。

## 常见坑

- 漏 `<span leaf>` 包裹是最高频致命错——校验脚本兜底，别跳过。
- 图片一律 `max-width:100%;height:auto;display:block;margin:0 auto`，不用 `width:100%`（小图会被拉糊）。
- 标点全角，代码块/URL/英文专名内部保持原样。
- 代码块用"每行一个 `<p style="margin:0">`"，**不用 `white-space:pre`**，缩进用全角空格。
- 段落已两端对齐且不缩进，靠段距分句群；长段落不拆。

## 画廊模式（选主题用）

用户说"看看有哪些主题""对比一下""不确定用哪套"时：

1. 从原文开头取到第一个章节标题后再一段（600–1,200 字），一字不改。
2. 六套各排这一段，**保留各自的结构签名与节奏**（不是只换颜色）。
3. 落盘 `gzh-output/<slug>/gallery/01-摸鱼绿.html` … `06-橄榄手记.html`。
4. 打包：
   ```bash
   python <SKILL_ROOT>/scripts/build_gallery.py <slug>/gallery -o <slug>/gallery.html
   ```
5. 画廊只用于看，定稿再出单主题全文。

## 维护主题

新主题放 `references/theme-{标识}.md`，必须含：设计变量表、正文段落组件、引用/列表/表格/图片组件、映射规则。再在 `heading-signatures.md` 补一条标题变体、`typeset-baseline.md` 补一行纸色，跑 `python <SKILL_ROOT>/scripts/component_lint.py <SKILL_ROOT>` 到 0 ERROR。
