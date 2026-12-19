# 青瓷 · `celadon`

> 宋体、2.0 行高、大留白。让长文有呼吸。
> 适合：随笔、文化评论、访谈、个人叙事。
> 规范实现：`scripts/gzh_themes.py` 的 `Celadon` 类；本文件是设计说明与手工微调参考。

## 设计变量

| 变量 | 值 | 用途 |
|---|---|---|
| 墨色 | `#2B3630` | 标题、正文加粗 |
| 正文 | `#33332E` | 正文段落 |
| 青瓷 | `#7E9A88` | 章节短线、列表标记、分割线、表头线 |
| 深青 | `#4C6355` | `==标记==`、行内代码文字、表头文字 |
| 青灰线 | `#DDE4DC` | 引用上下线、表格横线 |
| 纸色 | `#FDFCF7` | 正文容器底色（象牙白） |
| 浅青底 | `#EFF4EF` | 表头 |
| 代码底 | `#F5F7F3` | 代码块 |
| 宋体 | Georgia + Songti/SimSun 栈 | 标题与正文全部 |
| 参考文献 | `#46544B` / `#4C6355` | 文献正文 / 编号、URL 与标题 |
| 内边距 | `1px 20px` | 正文容器，留白最大（上下 1px 防 margin 塌陷） |

## 节奏

- 正文 17px / 行高 2.0 / 字距 0.02em / 段距 26px。
- 章节标题 24px 宋体左对齐，下方 22×1px 青灰短线；上间距 66px、下间距 28px。
- 小节标题 18px 宋体加粗；上间距 38px、下间距 14px。
- 列表行距 12px；引用上下 32px；代码块上下 8 / 26px。
- 参考文献 14.5px / 1.9 宋体，编号列 2.2em 悬挂缩进，条目距 15px；文献区上留白 64px。
- 分割线上下 42px；图片上下 30px。

## 组件

### 正文段落

```html
<p style="margin:0 0 26px;font-size:17px;line-height:2.0;letter-spacing:0.02em;color:#33332E;text-align:justify;"><span leaf="">正文段落，一字不改。</span></p>
```

### 章节标题 / 小节标题

见 `heading-signatures.md` 的「青瓷 · 留白式」。

### 引用

上下 1px 青灰细线，内部居中宋体，像诗集里的引文页；多段之间 12px。

```html
<section style="margin:32px 0;padding:22px 6px;border-top:1px solid #DDE4DC;border-bottom:1px solid #DDE4DC;">
  <p style="margin:0;font-size:17px;line-height:2.0;letter-spacing:0.03em;color:#46544B;text-align:center;"><span leaf="">引用原文，不加引号、不改措辞。</span></p>
</section>
```

### 列表

18px 悬挂缩进，`·` 用青瓷色；有序列表标记 `1.`、`2.`。行距 12px，比另外两套更松。

```html
<section style="margin:0 0 12px;padding-left:18px;text-indent:-18px;font-size:17px;line-height:2.0;letter-spacing:0.02em;color:#33332E;text-align:justify;">
  <span style="display:inline-block;width:18px;color:#7E9A88;font-weight:700;"><span leaf="">·</span></span>
  <span leaf="">列表项正文。</span>
</section>
```

### 表格

14px / 1.7，浅青表头 + 青瓷表头线；首列贴左、末列贴右。

```html
<table style="width:100%;border-collapse:collapse;font-size:14px;line-height:1.7;color:#33332E;">
  <tr>
    <th style="padding:11px 10px 11px 0;text-align:left;vertical-align:top;border-bottom:1.5px solid #7E9A88;font-weight:700;color:#3F5345;background:#EFF4EF;"><span leaf="">名称</span></th>
    <th style="padding:11px 0 11px 10px;text-align:right;vertical-align:top;border-bottom:1.5px solid #7E9A88;font-weight:700;color:#3F5345;background:#EFF4EF;"><span leaf="">数量</span></th>
  </tr>
  <tr>
    <td style="padding:10px 10px 10px 0;text-align:left;vertical-align:top;border-bottom:1px solid #DDE4DC;"><span leaf="">青瓷</span></td>
    <td style="padding:10px 0 10px 10px;text-align:right;vertical-align:top;border-bottom:1px solid #DDE4DC;"><span leaf="">3</span></td>
  </tr>
</table>
```

### 代码

浅青底 + 2px 青瓷左竖条；每行一个 `<p>`，缩进用 `&nbsp;`。

```html
<section style="margin:8px 0 26px;padding:16px 18px;background:#F5F7F3;border-left:2px solid #7E9A88;border-radius:0 4px 4px 0;">
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#3A4038;text-align:left;"><span leaf="">def hello():</span></p>
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#3A4038;text-align:left;"><span leaf="">&nbsp;&nbsp;&nbsp;&nbsp;return "world"</span></p>
</section>
```

### 图片

无边框、无阴影、不加图注；在图与正文之间留足 30px。

```html
<section style="margin:30px 0;text-align:center;"><span leaf=""><img src="图片URL" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;"></span></section>
```

### 参考文献与文中引用

文献区上方一道青灰通栏细线；标题 15px 宋体深青 `#4C6355`、字距 0.18em，下方 22×1px 青瓷短线。条目 14.5px / 1.9 宋体、`#46544B`，编号 `[1]` 与 URL 用深青 `#4C6355`。编号列 2.2em 悬挂缩进，URL 独占一行，条目距 15px，文献区上留白 64px。文中引用为 0.72em 深青上标。结构与手工示例见 `common-components.md`。

### 分割线

居中 22px 青瓷细线，用于原文 `---`。

```html
<section style="margin:42px 0;"><section style="width:22px;height:1px;background:#7E9A88;margin:0 auto;"><span leaf=""><br></span></section></section>
```

## 与另外两套的差异

- 唯一「正文也用宋体」的一套：慢读、文学性最强。
- 唯一「引用居中、上下细线」的一套：把引语当诗行，而不是强调块。
- 行高 2.0、段距 26px、内边距 20px：三套里呼吸感最大。

## 手工微调

青瓷色 `#7E9A88` 饱和度低，不要在手机上再调淡。正文 17px 已经是宋体在 Windows 上的下限，再小会掉质感。段距不要低于 24px，否则留白主题失去意义。
