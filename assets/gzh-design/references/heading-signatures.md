# 六套主题的结构签名

保真模式去掉了编号、英文标签、引言卡和目录之后，六套主题只剩「标题 + 段落」两个元件。差异必须落在这两个元件的**形态与节奏**上，而不是只有配色。

本文件是章节标题与节奏的**唯一来源**，SKILL.md 引用它；主题库里的编号版标题只在需要编号时使用。

## 速查

| 主题 | 页边距 | 正文 | 段距 | 章节标题形态 |
|---|---|---|---|---|
| 红白色系 | 10px | 16px / 1.9 | 20px | 左对齐 22px + 下方 48px 红短线 |
| 石墨极简 | 10px | 16px / 1.9 | 24px | 居中 20px + 上下双细线 |
| 留白禅意 | 20px | 16px / 2.0 | 28px | 衬线 24px 左对齐，无线，上方 64px 留白 |
| 摸鱼绿 | 20px | 15px / 1.9 | 18px | 左对齐 22px + 前置 4×22px 绿色竖块 |
| 摸鱼票据 | 20px | 15px / 1.9 | 20px | 左对齐 20px，上下各 2px 黑线夹住 |
| 橄榄手记 | 12px | 16px / 1.9 | 20px | 黑底白字反白标题条 |

正文一律两端对齐、不缩进。数字锚点用 `#8C6A4A` 加粗，全篇 ≤5 处。

---

## 红白色系 · 编辑式

```html
<section style="margin:56px 0 20px;padding:0 10px;">
  <h3 style="margin:0;font-size:22px;font-weight:800;color:#1C1917;letter-spacing:0.5px;line-height:1.35;text-align:left;">
    <span leaf="">{{章节标题}}</span>
  </h3>
  <section style="width:48px;height:2px;background:#DC2626;margin-top:14px;">
    <span leaf=""><br></span>
  </section>
</section>
```

## 石墨极简 · 档案式

```html
<section style="margin:48px 0 24px;padding:0 10px;">
  <section style="padding:18px 0;border-top:1px solid #E4E4E7;border-bottom:1px solid #E4E4E7;">
    <h3 style="margin:0;font-size:20px;font-weight:800;color:#27272A;letter-spacing:0.5px;line-height:1.35;text-align:center;">
      <span leaf="">{{章节标题}}</span>
    </h3>
  </section>
</section>
```

## 留白禅意 · 诗行式

```html
<section style="margin:64px 0 24px;padding:0 20px;">
  <h3 style="margin:0;font-family:'Noto Serif SC',Georgia,'Times New Roman',serif;font-size:24px;font-weight:700;color:#2B2B2B;letter-spacing:0.8px;line-height:1.5;text-align:left;">
    <span leaf="">{{章节标题}}</span>
  </h3>
</section>
```

## 摸鱼绿 · 杂志式

```html
<section style="margin:52px 0 18px;padding:0 20px;">
  <section style="display:flex;align-items:center;gap:14px;">
    <span style="width:4px;height:22px;background:#059669;border-radius:2px;"><span leaf=""><br></span></span>
    <h3 style="margin:0;font-size:22px;font-weight:900;color:#111827;letter-spacing:0.3px;line-height:1.35;text-align:left;">
      <span leaf="">{{章节标题}}</span>
    </h3>
  </section>
</section>
```

## 摸鱼票据 · 凭证式

```html
<section style="margin:52px 0 20px;padding:0 20px;">
  <section style="padding:14px 0;border-top:2px solid #1a1a1a;border-bottom:2px solid #1a1a1a;">
    <h3 style="margin:0;font-size:20px;font-weight:800;color:#1a1a1a;letter-spacing:0.5px;line-height:1.35;text-align:left;">
      <span leaf="">{{章节标题}}</span>
    </h3>
  </section>
</section>
```

## 橄榄手记 · 内刊式

```html
<section style="margin:52px 0 20px;padding:0 12px;">
  <section style="background:#1e1f23;padding:14px 18px;border-radius:4px;">
    <h3 style="margin:0;font-size:20px;font-weight:800;color:#ffffff;letter-spacing:0.5px;line-height:1.4;text-align:left;font-family:'IBM Plex Sans',-apple-system,sans-serif;">
      <span leaf="">{{章节标题}}</span>
    </h3>
  </section>
</section>
```

---

## 换主题时同步改的三处

1. 容器页边距（10 / 12 / 20px）
2. 正文行高与段距（见速查表）
3. 上面的章节标题变体

其余（纸色、正文色、强调色、数字锚点）仍在各自的 `theme-*.md` 变量表里。
