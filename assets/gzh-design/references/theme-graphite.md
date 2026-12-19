# 石墨极简 · `graphite`

> 灰阶、细线、留白。把注意力全部交给内容。
> 适合：科技评论、产品分析、专业观点、方法论。
> 规范实现：`scripts/gzh_themes.py` 的 `Graphite` 类；本文件是设计说明与手工微调参考。

## 设计变量

| 变量 | 值 | 用途 |
|---|---|---|
| 墨色 | `#1B1A18` | 标题、列表标记、竖条、表头线 |
| 正文 | `#2C2A27` | 正文段落 |
| 次级文字 | `#6E6962` | 删除线、注释性文字 |
| 细线 | `#D9D4CB` | 章节标题上方通栏线、表格横线 |
| 纸色 | `#FFFFFF` | 正文容器底色 |
| 纸色块 | `#F4F2ED` | 代码块、行内代码 |
| 引用文字 | `#4B4740` | 引用块正文 |
| 强调深色 | `#5C4A38` | `==标记==`、行内代码文字 |
| 参考文献 | `#4B4740` / `#5C4A38` / `#6E6962` | 文献正文 / 编号与 URL / 文献标题 |
| 无衬线 | 系统无衬线栈 | 全部文字 |
| 内边距 | `1px 12px` | 正文容器（上下 1px 防 margin 塌陷） |

## 节奏

- 正文 16px / 行高 1.85 / 字距 0.01em / 段距 22px。
- 章节标题 21px，上方 1px 通栏细线，上间距 56px、下间距 26px。
- 小节标题 17px，上间距 34px、下间距 12px。
- 列表行距 10px；引用上下 28 / 24px；代码块上下 8 / 26px。
- 参考文献 14px / 1.85，编号列 2.2em 悬挂缩进，条目距 14px；文献区上留白 56px。
- 分割线上下 40px；图片上下 30px。

## 组件

### 正文段落

```html
<p style="margin:0 0 22px;font-size:16px;line-height:1.85;letter-spacing:0.01em;color:#2C2A27;text-align:justify;"><span leaf="">正文段落，一字不改。</span></p>
```

### 章节标题 / 小节标题

见 `heading-signatures.md` 的「石墨极简 · 档案式」。

### 引用

无底色，只留 2px 墨色竖条。适合原文引语、短金句。

```html
<section style="margin:28px 0 24px;padding:2px 0 2px 18px;border-left:2px solid #1B1A18;">
  <p style="margin:0;font-size:16px;line-height:1.85;letter-spacing:0.01em;color:#4B4740;text-align:left;"><span leaf="">引用原文，不加引号、不改措辞。</span></p>
</section>
```

### 列表

18px 悬挂缩进，`·` 用墨色。有序列表把标记换成 `1.`、`2.`，宽度不变。

```html
<section style="margin:0 0 10px;padding-left:18px;text-indent:-18px;font-size:16px;line-height:1.85;letter-spacing:0.01em;color:#2C2A27;text-align:justify;">
  <span style="display:inline-block;width:18px;color:#1B1A18;font-weight:700;"><span leaf="">·</span></span>
  <span leaf="">列表项正文。</span>
</section>
```

### 表格

14px / 1.7，只用横线；表头 1.5px 墨线，首列贴左、末列贴右。

```html
<table style="width:100%;border-collapse:collapse;font-size:14px;line-height:1.7;color:#2C2A27;">
  <tr>
    <th style="padding:11px 10px 11px 0;text-align:left;vertical-align:top;border-bottom:1.5px solid #1B1A18;font-weight:700;color:#1B1A18;"><span leaf="">名称</span></th>
    <th style="padding:11px 0 11px 10px;text-align:right;vertical-align:top;border-bottom:1.5px solid #1B1A18;font-weight:700;color:#1B1A18;"><span leaf="">数量</span></th>
  </tr>
  <tr>
    <td style="padding:10px 10px 10px 0;text-align:left;vertical-align:top;border-bottom:1px solid #D9D4CB;"><span leaf="">石墨</span></td>
    <td style="padding:10px 0 10px 10px;text-align:right;vertical-align:top;border-bottom:1px solid #D9D4CB;"><span leaf="">1</span></td>
  </tr>
</table>
```

### 代码

浅灰底 + 3px 墨色左竖条；每行一个 `<p>`，缩进用 `&nbsp;`。

```html
<section style="margin:8px 0 26px;padding:16px 18px;background:#F4F2ED;border-left:3px solid #1B1A18;border-radius:0 4px 4px 0;">
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#33302B;text-align:left;"><span leaf="">def hello():</span></p>
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#33302B;text-align:left;"><span leaf="">&nbsp;&nbsp;&nbsp;&nbsp;return "world"</span></p>
</section>
```

### 图片

无边框、无阴影、不加图注；居中按原尺寸显示。

```html
<section style="margin:30px 0;text-align:center;"><span leaf=""><img src="图片URL" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;"></span></section>
```

### 参考文献与文中引用

文献区上方一道通栏细线，13px 灰褐字距标题；条目 14px / 1.85 无衬线、`#4B4740`，编号与 URL 用暖棕 `#5C4A38`。编号列 2.2em 悬挂缩进，URL 独占一行并允许断行。文中引用为 0.72em 暖棕上标。结构与手工示例见 `common-components.md`。

### 分割线

通栏 1px 细线，用于原文 `---`。

```html
<section style="margin:40px 0;height:1px;background:#D9D4CB;"><span leaf=""><br></span></section>
```

## 与另外两套的差异

- 唯一全无衬线的一套：标题、正文、列表都用系统无衬线。
- 唯一用「通栏细线 + 紧排标题」的章节签名；不居中、不用彩色。
- 强调色等于墨色：全篇只有灰阶和一丁点暖棕用在标记与行内代码上。

## 手工微调

只改三个地方：`#1B1A18`（墨色）、`#D9D4CB`（细线）、`22px`（段距）。三处之外不要加装饰——这套的质感来自「少」。
