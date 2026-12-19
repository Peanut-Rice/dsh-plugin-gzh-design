# 朱砂 · `vermilion`

> 白纸、宋体、朱红。给观点文章一层印刷品的重量。
> 适合：观点文章、深度报道、品牌叙事、行业观察。
> 规范实现：`scripts/gzh_themes.py` 的 `Vermilion` 类；本文件是设计说明与手工微调参考。

## 设计变量

| 变量 | 值 | 用途 |
|---|---|---|
| 墨色 | `#1A1815` | 正文加粗、标题、表头线 |
| 正文 | `#2B2723` | 正文段落 |
| 朱红 | `#B23A2E` | 章节短线、左竖条、列表标记、分割线、表头线 |
| 深朱 | `#8C2C23` | `==标记==`、行内代码文字、表头文字 |
| 暖灰线 | `#E5DDD3` | 表格横线、图片描边 |
| 纸色 | `#FFFDFB` | 正文容器底色 |
| 暖红底 | `#FBF4F1` | 引用块 |
| 表头底 | `#F8F1ED` | 表格表头 |
| 代码底 | `#F7F4EF` | 代码块 |
| 宋体 | Georgia + Songti/SimSun 栈 | 章节标题、文章标题 |
| 参考文献 | `#4B423C` / `#B23A2E` / `#8C2C23` | 文献正文 / 编号 / URL 与标题 |
| 内边距 | `1px 14px` | 正文容器（上下 1px 防 margin 塌陷） |

## 节奏

- 正文 16.5px / 行高 1.9 / 字距 0.02em / 段距 24px。
- 章节标题 23px 宋体居中，上方 26×2px 朱红短线；上间距 60px、下间距 26px。
- 小节标题 17.5px 无衬线加粗 + 3px 朱红左竖条；上间距 38px、下间距 14px。
- 列表行距 10px；引用上下 28 / 24px；代码块上下 8 / 26px。
- 参考文献 14px / 1.9 宋体，编号列 2.2em 悬挂缩进，条目距 15px；文献区上留白 60px。
- 分割线上下 40px；图片上下 30px。

## 组件

### 正文段落

```html
<p style="margin:0 0 24px;font-size:16.5px;line-height:1.9;letter-spacing:0.02em;color:#2B2723;text-align:justify;"><span leaf="">正文段落，一字不改。</span></p>
```

### 章节标题 / 小节标题

见 `heading-signatures.md` 的「朱砂 · 期刊式」。

### 引用

暖红底 + 3px 朱红左竖条，右下 4px 圆角。多段引用共用一块底，段间 10px。

```html
<section style="margin:28px 0 24px;padding:18px 20px;background:#FBF4F1;border-left:3px solid #B23A2E;border-radius:0 4px 4px 0;">
  <p style="margin:0;font-size:16px;line-height:1.9;letter-spacing:0.02em;color:#3B2F2A;text-align:left;"><span leaf="">引用原文，不加引号、不改措辞。</span></p>
</section>
```

### 列表

18px 悬挂缩进，`·` 用朱红；有序列表标记 `1.`、`2.`。

```html
<section style="margin:0 0 10px;padding-left:18px;text-indent:-18px;font-size:16.5px;line-height:1.9;letter-spacing:0.02em;color:#2B2723;text-align:justify;">
  <span style="display:inline-block;width:18px;color:#B23A2E;font-weight:700;"><span leaf="">·</span></span>
  <span leaf="">列表项正文。</span>
</section>
```

### 表格

14px / 1.7，暖色表头 + 朱红表头线；首列贴左、末列贴右。

```html
<table style="width:100%;border-collapse:collapse;font-size:14px;line-height:1.7;color:#2B2723;">
  <tr>
    <th style="padding:11px 10px 11px 0;text-align:left;vertical-align:top;border-bottom:1.5px solid #B23A2E;font-weight:700;color:#7A2C25;background:#F8F1ED;"><span leaf="">名称</span></th>
    <th style="padding:11px 0 11px 10px;text-align:right;vertical-align:top;border-bottom:1.5px solid #B23A2E;font-weight:700;color:#7A2C25;background:#F8F1ED;"><span leaf="">数量</span></th>
  </tr>
  <tr>
    <td style="padding:10px 10px 10px 0;text-align:left;vertical-align:top;border-bottom:1px solid #E5DDD3;"><span leaf="">朱砂</span></td>
    <td style="padding:10px 0 10px 10px;text-align:right;vertical-align:top;border-bottom:1px solid #E5DDD3;"><span leaf="">2</span></td>
  </tr>
</table>
```

### 代码

暖白底 + 3px 朱红左竖条；每行一个 `<p>`，缩进用 `&nbsp;`。

```html
<section style="margin:8px 0 26px;padding:16px 18px;background:#F7F4EF;border-left:3px solid #B23A2E;border-radius:0 4px 4px 0;">
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#332F2A;text-align:left;"><span leaf="">def hello():</span></p>
  <p style="margin:0;font-family:'SF Mono',Consolas,Monaco,'Courier New',monospace;font-size:13px;line-height:1.75;color:#332F2A;text-align:left;"><span leaf="">&nbsp;&nbsp;&nbsp;&nbsp;return "world"</span></p>
</section>
```

### 图片

1px 暖灰描边 + 6px 白边，像印刷品里的图版；不加图注。

```html
<section style="margin:30px 0;padding:6px;background:#FFFFFF;border:1px solid #E5DDD3;border-radius:4px;text-align:center;"><span leaf=""><img src="图片URL" alt="" style="max-width:100%;height:auto;display:block;margin:0 auto;"></span></section>
```

### 参考文献与文中引用

文献区上方一道暖灰通栏细线；标题 15px 宋体深朱 `#8C2C23`、字距 0.2em，上方 22×2px 朱红短线。条目 14px / 1.9 宋体、`#4B423C`，编号 `[1]` 用朱红 `#B23A2E`，URL 用深朱 `#8C2C23` 并独占一行。编号列 2.2em 悬挂缩进，条目距 15px，文献区上留白 60px。文中引用为 0.72em 深朱上标。结构与手工示例见 `common-components.md`。

### 分割线

居中 36px 朱红细线，用于原文 `---`。

```html
<section style="margin:40px 0;"><section style="width:36px;height:1px;background:#B23A2E;margin:0 auto;"><span leaf=""><br></span></section></section>
```

## 与另外两套的差异

- 唯一「居中宋体标题」的一套：阅读节奏是期刊式的，不是左对齐的网页式。
- 唯一有暖红底引用块与图片描边的一套：块面感最强。
- 朱红只做线和极小面积的点，不做大面积底色。

## 手工微调

朱红 `#B23A2E` 是全篇唯一的彩色。想更沉，换 `#9C3328`；想更亮，换 `#C24434`。不要同时改深朱 `#8C2C23`——它是给正文里标记用的，必须比朱红更深。
