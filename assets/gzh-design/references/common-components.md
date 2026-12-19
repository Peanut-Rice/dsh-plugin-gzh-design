# 跨主题组件约定

> 三套风格的代码块、图片、表格、行内代码走同一套结构，只换颜色变量。
> **默认由 `scripts/build_gzh.py` 自动生成**；本文件用于手工微调或特殊结构，不要日常手写。
> 示例配色取朱砂（`#B23A2E` / `#F7F4EF` / `#E5DDD3`），换主题时替换为对应 `theme-*.md` 的变量。

## 语义映射

| 原文 | 组件 | 说明 |
|---|---|---|
| ` ```代码``` ` | 代码块 | 每行一个 `<p>`，缩进用 `&nbsp;` |
| 行内 `` `code` `` | 行内代码 | 0.92em 等宽 + 浅底，不改字号层级 |
| `![](url)` | 图片 | 居中、原比例、无图注 |
| `\|表格\|` | 表格 | 14px、只用横线、对齐跟 Markdown |
| `[文字](url)` | 纯文本 | 微信会剥离 `<a>`，只保留文字 |
| `---` | 分割线 | 按主题的细线组件 |
| `> 引用` | 引用块 | 按主题的引用组件 |

## 代码块

结构固定：外层浅底 + 主题左竖条，内层逐行 `<p>`。**不要用 `white-space:pre`**——HTML 源码里的换行和缩进会被渲染成大左缩进和空行。

```html
<section style="margin:8px 0 26px;padding:16px 18px;background:#F7F4EF;border-left:3px solid #B23A2E;border-radius:0 4px 4px 0;">
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#332F2A;text-align:left;"><span leaf="">第一行代码</span></p>
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#332F2A;text-align:left;"><span leaf="">&nbsp;&nbsp;&nbsp;&nbsp;缩进四个空格</span></p>
  <p style="margin:0;font-size:13px;line-height:1.75;"><span leaf=""><br></span></p>
</section>
```

- 空行写成 `<p style="margin:0;font-size:13px;line-height:1.75"><span leaf=""><br></span></p>`。
- 行内引号、半角符号保持原样，不做中文标点归一化。
- 语言名、行号、窗口圆点都不加（会新增文字/装饰，且公众号里容易被过滤）。

## 行内代码

```html
<span style="font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:0.92em;background:#F7F4EF;color:#8C2C23;padding:1px 5px;border-radius:3px;"><span leaf="">SKILL.md</span></span>
```

## 图片

- `max-width:100%;height:auto;display:block;margin:0 auto`，**不要 `width:100%`**。
- 不加图注、不加圆角阴影（朱砂只有 1px 描边 + 6px 白边）。
- `alt` 只用于无障碍，不渲染成说明文字；不编造图床链接。
- 本地图片由构建脚本复制到产物 `assets/`；公众号不读本地路径，发布前在后台重新上传。
- 图片缺失时不造「待补素材」文案（那会新增原文没有的字），只在预览页脚提示。

```html
<section style="margin:30px 0;text-align:center;"><span leaf=""><img src="图片URL" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;"></span></section>
```

## 表格

- 表头一行、正文行若干；不合并单元格、不加竖线。
- 列对齐跟 Markdown 的 `:---` / `:---:` / `---:`。
- 首列 `padding-left:0`、末列 `padding-right:0`，表格左右与正文对齐。
- 表内文字 14px / 1.7；单元格里可以放加粗与行内代码。

## 链接

公众号编辑器会剥离 `<a>` 标签。链接只保留可点击的文字，不加下划线、不改颜色：

```html
<span leaf="">链接文字</span>
```

文末需要放原文链接时，用公众号后台的「阅读原文」，不要在正文里人造一行链接说明。

## 分隔线

原文里的 `---` 才生成，不在章节之间自行加线。三套的线型见各自 `theme-*.md`。

## 参考资料注脚

以「参考资料：」「参考来源：」「资料来源：」「数据来源：」开头的短段落，会自动变成 **13px 灰色注脚 + 上方 1px 细线**（40px 上留白）。文字一字不改，只是把资料来源从正文里区分出来。

```html
<section style="margin:40px 0 0;padding-top:16px;border-top:1px solid #E5DDD3;">
  <p style="margin:0;font-size:13px;line-height:1.8;letter-spacing:0.01em;color:#7A7068;text-align:left;"><span leaf="">参考资料：Peter Walker, OpenRouter, State of AI 2026</span></p>
</section>
```

## 参考文献区与文中引用

以「参考文献」「参考资料」「引用文献」「参考书目」「主要参考文献」「References」「Bibliography」「Works Cited」为标题的章节（任意标题级别），会自动排成参考文献区，直到下一个标题出现。它和上面的「参考资料：……」短注脚是两种组件：短注脚是一段带前缀的来源说明，文献区是独立章节。

- **条目输入**：`[1] …`、`\[1\] …`、`［1］ …`、`（1） …`、`1. …`，或 Markdown 有/无序列表都行；没有空行分隔的 `[1] … [2] …` 也会按编号拆条。
- **不改内容**：编号统一显示为 `[n]`；条目正文继承原文的加粗、行内代码等。不新增文献、不改写条目、不编造编号。
- **悬挂缩进**：编号放在定宽 `inline-block` 里，条目用 `padding-left` + 负 `text-indent`，续行与条目正文左对齐。编号位数越多，宽度按 `max(2.2em, 最长编号字符数 × 0.55em + 0.55em)` 自适应。
- **URL**：裸 URL 与 `[题名](url)` 中的 URL 都单独起一行（`<br>`），可断行：`word-break:break-word;overflow-wrap:anywhere`。只保留纯文字，不生成会被微信剥离的 `<a>`；URL 末尾的句读会还给正文。
- **文中引用**：`[1]`、`\[1\]`、`[1,3]`、`[1–3]` 等编号自动变成 `0.72em` 上标、主题深色、加粗，编号文字原样。`[1](url)` 仍按普通 Markdown 链接处理，不当作引用。
- **防掉行**：引用编号的 `<span leaf>` 内前置 U+2060 词连接符（`&#8288;`），让句末引用紧跟上一句，不单独掉到下一行；校验与保真比对会忽略这个不可见字符。
- **行高**：引用编号不写 `line-height:0`，继承正文的数值行高（随 `0.72em` 字号等比缩小），避免公众号预检把带引用的段落提示为「行高异常」；上标仍由 `vertical-align:super` 实现。

正文引用（朱砂示例，其余两套只把 `color` 换成各自 `accent_deep`）：

```html
<span style="font-size:0.72em;color:#8C2C23;font-weight:700;vertical-align:super;letter-spacing:0.02em;white-space:nowrap;"><span leaf="">&#8288;[1]</span></span>
```

文献区结构（朱砂示例；石墨与青瓷的字体、字号、颜色、线与留白见各自 `theme-*.md`）：

```html
<section style="margin:60px 0 0;padding-top:18px;border-top:1px solid #E5DDD3;">
  <section style="margin:0 0 18px;">
    <section style="width:22px;height:2px;background:#B23A2E;margin:0 0 12px;"><span leaf=""><br></span></section>
    <h4 style="margin:0;font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:15px;line-height:1.6;font-weight:700;letter-spacing:0.2em;color:#8C2C23;text-align:left;"><span leaf="">参考文献</span></h4>
  </section>
  <section style="margin:0 0 15px;font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:14px;line-height:1.9;letter-spacing:0.01em;color:#4B423C;text-align:left;padding-left:2.2em;text-indent:-2.2em;"><span style="display:inline-block;width:2.2em;text-indent:0;vertical-align:top;color:#B23A2E;font-weight:700;"><span leaf="">[1]</span></span><span leaf="">OpenRouter. </span><strong style="font-weight:700;color:#1A1815;"><span leaf="">State of AI 2026</span></strong><span leaf="">. 2026.</span><br><span style="font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:0.93em;letter-spacing:0;color:#8C2C23;word-break:break-word;overflow-wrap:anywhere;"><span leaf="">https://openrouter.ai/state-of-ai/2026</span></span></section>
</section>
```
