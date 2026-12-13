# 三套的标题签名与节奏

保真模式去掉了编号、英文标签、引言卡和目录，剩下能做文章的只有「标题 + 段落」。三套的差异必须落在**标题形态、行距、留白**上，而不是只换颜色。

本文件是章节标题的速查表；**规范实现**在 `scripts/gzh_themes.py`，改代码后同步这里。

## 速查

| 风格 | 章节标题（H2） | 小节标题（H3） | 正文节奏 |
|---|---|---|---|
| 石墨极简 | 左对齐 21px 无衬线，上方 1px 通栏细线 | 17px 无衬线加粗，无装饰 | 16px / 1.85，段距 22px |
| 朱砂 | 居中 23px 宋体，上方 26×2px 朱红短线 | 17.5px 无衬线加粗 + 3px 朱红左竖条 | 16.5px / 1.9，段距 24px |
| 青瓷 | 左对齐 24px 宋体，下方 22×1px 青灰短线 | 18px 宋体加粗，无装饰 | 17px / 2.0，段距 26px |

正文一律两端对齐、不缩进。标题只套样式，原文一字不改（`结语：` 这类前缀也保留）。

---

## 石墨极简 · 档案式

```html
<section style="margin:56px 0 26px;">
  <section style="height:1px;background:#D9D4CB;margin:0 0 20px;"><span leaf=""><br></span></section>
  <h3 style="margin:0;font-size:21px;line-height:1.55;font-weight:700;letter-spacing:0.04em;color:#1B1A18;text-align:left;">
    <span leaf="">章节标题</span>
  </h3>
</section>
```

小节：

```html
<h4 style="margin:34px 0 12px;font-size:17px;line-height:1.6;font-weight:700;letter-spacing:0.03em;color:#1B1A18;text-align:left;"><span leaf="">小节标题</span></h4>
```

## 朱砂 · 期刊式

```html
<section style="margin:60px 0 26px;text-align:center;">
  <section style="width:26px;height:2px;background:#B23A2E;margin:0 auto 16px;"><span leaf=""><br></span></section>
  <h3 style="margin:0;font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:23px;line-height:1.5;font-weight:700;letter-spacing:0.06em;color:#1A1815;text-align:center;">
    <span leaf="">章节标题</span>
  </h3>
</section>
```

小节：

```html
<h4 style="margin:38px 0 14px;padding-left:12px;border-left:3px solid #B23A2E;font-size:17.5px;line-height:1.5;font-weight:700;letter-spacing:0.02em;color:#1A1815;text-align:left;"><span leaf="">小节标题</span></h4>
```

## 青瓷 · 留白式

```html
<section style="margin:66px 0 28px;">
  <h3 style="margin:0;font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:24px;line-height:1.6;font-weight:700;letter-spacing:0.06em;color:#2B3630;text-align:left;">
    <span leaf="">章节标题</span>
  </h3>
  <section style="margin-top:18px;width:22px;height:1px;background:#7E9A88;"><span leaf=""><br></span></section>
</section>
```

小节：

```html
<h4 style="margin:38px 0 14px;font-family:Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',SimSun,'STSong',serif;font-size:18px;line-height:1.7;font-weight:700;letter-spacing:0.04em;color:#2B3630;text-align:left;"><span leaf="">小节标题</span></h4>
```

---

## 换风格时同步改的三处

1. 正文字号 / 行高 / 段距 / 内边距（见 `typeset-baseline.md`）。
2. 章节标题与小节标题的形态（本文件）。
3. 引用、列表标记、分割线、图片框（见各自 `theme-*.md`）。

## 共性

- 章节标题前留白 ≥ 54px，给上一节收束；标题到正文 ≥ 26px。
- 标题字号与正文相差 5–7px，靠字重（700）和留白拉层级，不靠夸张字号。
- 标题不使用下划线、色块底、编号、英文小标。
- 小节标题不抢章节标题：字号只比正文大 1–2px，靠加粗和间距区分。
