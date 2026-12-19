---
name: gzh-design
description: 微信公众号文章排版。把 Markdown / DOCX / 纯文本排成可直接粘贴进公众号编辑器的 HTML，一次产出石墨极简、朱砂、青瓷三套完整排版，合成一个带复制按钮的预览页。严格保真：只做排版，不新增引言卡、目录、编号、END、签名等原文没有的内容。触发场景：提到"公众号排版""公众号文章""微信排版"，或要求把文章转成公众号 HTML。不用于生成普通网页/落地页/PPT。
---

# 公众号排版助手

只做一件事：把已有文章排成公众号能直接粘贴的 HTML。不写内容、不做摘要、不加装饰段。

**每次默认出三套**（石墨极简 / 朱砂 / 青瓷），全部装进**一个预览 HTML**，用户切标签看、挑一套复制。不再询问「用哪个主题」。

## 内容保真（最高优先级）

输出里的每个字都来自原文：不新增、不删除、不改写、不合并，**保持原文分段、不拆段**。

- **不加**：引言卡、本文看点、目录、章节编号、英文标签、END 线、签名区、点赞引导、数据卡、金句摘录块。
- **只加样式**：字号、行高、段距、对齐、章节标题形态、装饰性细线与底色。
- **不加下划线、不加浅底、不加高亮**：原文 `<u>`/`*斜体*` 映射为加粗，`==标记==` 映射为主题深色加粗。
- **标题默认不进正文**：公众号后台单独填标题，预览页刊头显示；需要进正文时加 `--with-title`。
- 原文没有的引用、列表、表格、图片、代码块，一律不造。

完整规则见 `references/fidelity-mode.md`。

## 运行环境

- **资源根**：本文件所在目录（`<SKILL_ROOT>`）。`references/…`、`scripts/…` 都相对它，调用脚本用绝对路径。
- **Python**：用 `python`（Windows 没有 `python3`）。不确定解释器时先调 `load_workspace_dependencies`。
- **产物**：写工作区的 `gzh-output/<文章slug>/`，不要写进 `<SKILL_ROOT>`。
- **复制**：预览页的按钮只在**系统浏览器**里生效；DSH 侧栏预览会禁用脚本。让用户右键「在应用中打开」或双击用 Chrome/Edge 打开。
- **询问用户**：只在输入结构明显错乱、排下去必然返工时用 `ask_user_question`；主题不问。

## 工作流

1. **输入归一化**：`.md` 直接用；`.docx` 跑 `python <SKILL_ROOT>/scripts/extract_docx.py 文章.docx`；纯文本按 `references/format-normalize.md` 推断段落与已有标题，**不自拟标题**；PDF 只做分页阅读与清噪。
2. **一条命令出三套 + 预览**：
   ```bash
   python <SKILL_ROOT>/scripts/build_gzh.py 文章.md -o gzh-output/<slug>
   ```
   脚本会：解析 Markdown → 生成三套正文片段 → 复制本地图片到 `assets/` → 套用合规校验（0 ERROR / 0 WARNING）与文字保真检查（100%）→ 写出**一个** `<slug>_三风格预览.html`。
3. **看脚本输出**：
   - 出现 `❌` / `⚠️`：改**输入 Markdown** 或引擎，再跑一次；不要用 `--allow-warnings` 糊过去。
   - 三套都 `✅` 才算完成。
4. **交付**：告诉用户预览文件路径、怎么切风格、怎么复制。附一句决策说明（识别出的章节数、图片数、是否含表格/代码、有没有图片需要重新上传）。
5. **用户指定某一套**：三套预览里都有，直接说「看第 N 个标签」即可。只有用户明确要「单套文件」时才加 `--styles graphite`（或 `vermilion` / `celadon`）。

## 命令参考

```bash
# 默认：三套 + 一个预览页
python <SKILL_ROOT>/scripts/build_gzh.py 文章.md -o gzh-output/<slug>

# 预览页里也带上文章标题（少数需要正文重复标题的场景）
python <SKILL_ROOT>/scripts/build_gzh.py 文章.md -o gzh-output/<slug> --with-title

# 额外落盘三份纯正文片段，便于别处使用
python <SKILL_ROOT>/scripts/build_gzh.py 文章.md -o gzh-output/<slug> --fragments

# 单套（用户明确要求时）
python <SKILL_ROOT>/scripts/build_gzh.py 文章.md -o gzh-output/<slug> --styles vermilion

# 校验已有预览页里内嵌的三套片段
python <SKILL_ROOT>/scripts/validate_gzh_html.py --preview <预览.html>
```

产物命名固定：`gzh-output/<slug>/<slug>_三风格预览.html`。单套时是 `<slug>_<风格名>预览.html`。

## 脚本自动处理（无需指令）

- 中文语境里的半角 `, ; ! ? :`、括号、引号统一成全角；`...` → `……`；英文撇号 → `’`。
- 原文 `#` / `##` / `###` 分别成为文章标题 / 章节标题 / 小节标题；文章标题默认不进正文。
- 以「参考资料：」「参考来源：」「资料来源：」「数据来源：」开头的短段落，自动变成 **13px 灰色注脚 + 上方细线**。
- 以「参考文献」「参考资料」「引用文献」「参考书目」「References」「Bibliography」等为标题的独立章节，自动排成**参考文献区**：编号对齐、悬挂缩进、URL 独占一行可断行；条目支持 `[1]`、`\[1\]`、`（1）`、`1.` 和 Markdown 列表。正文里的 `[1]`、`\[1\]`、`[1,3]` 变成 **0.72em 主题深色上标**并紧跟上一句，不新增或改写编号。
- 原文的 `---` 变成主题分割线；`~~删除~~` 变成灰字删除线；`==标记==` 变成主题强调色加粗。
- 文中的相对路径图片复制到产物 `assets/`，预览页可见；公众号里仍需重新上传。
- 三套产物逐套跑平台合规与文字保真检查，不过关直接非零退出。

## 平台红线

- **禁止**：`<style>`/`<script>`/`<div>`、`class`/`id`、`position:fixed|absolute|sticky`、`float`、`@media`、`@keyframes`、`display:grid`、CSS 变量、外部字体、渐变、阴影。
- **必须**：样式全部内联；每个文字节点用 `<span leaf="">` 包裹；装饰性空元素内部放 `<span leaf=""><br></span>`。
- **不要**：把 `font-size` 打在 `<strong>` 上；同一个 `<p>` 里混多种字号。
- 以上约束针对**被粘贴的正文片段**；预览页外壳（标签、按钮、脚本、卡片阴影）不进入剪贴板，不受约束。

## 常见坑

- 漏 `<span leaf>` 包裹是最高频致命错——校验脚本兜底，别跳过。
- 图片一律 `max-width:100%;height:auto;display:block;margin:0 auto`，不用 `width:100%`（小图会被拉糊）。
- 代码块用「每行一个 `<p style="margin:0">`」，**不用 `white-space:pre`**，缩进用 `&nbsp;`；代码内不归一化标点。
- 段落已两端对齐且不缩进，靠段距分句群；长段落不拆。
- 链接在公众号里会被剥掉 `<a>`，只留文字；不造「点击阅读」。
- 外链图会被拦截、本地图公众号读不到；预览页脚会提示，交付时也要说明需要重新上传。

## 手工兜底（仅特殊情况）

引擎覆盖标题、段落、引用、列表、表格、图片、代码、分割线、参考文献。遇到引擎表达不了的复杂结构（例如自定义数据卡、嵌套引用里的表格）且用户明确要保留时，才按 `references/theme-*.md` 手写该段的内联 HTML，并单独跑校验：

```bash
python <SKILL_ROOT>/scripts/validate_gzh_html.py 片段.html
```

默认路径永远是脚本，不手写整篇——手写会引入 3 倍的 token 成本和不可控的样式漂移。

## 维护三套风格

风格的单一定义来源是 `scripts/gzh_themes.py`（`Graphite` / `Vermilion` / `Celadon`），`references/theme-*.md` 是设计说明。改完设计同步文档，然后跑：

```bash
python <SKILL_ROOT>/scripts/component_lint.py <SKILL_ROOT>
python -m unittest discover -p "test_*.py"   # 在 scripts/ 目录
```
