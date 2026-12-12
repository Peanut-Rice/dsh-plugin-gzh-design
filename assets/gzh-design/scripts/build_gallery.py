#!/usr/bin/env python3
"""把同一段原文的多个主题样张拼成一个画廊页（选主题用，不用于粘贴）。

六套主题排的是同一段原文，页面上纵向堆叠、每块前面一行主题名。
画廊页本身带 <style>，只用于浏览：定稿请出单主题全文，不要把画廊复制进公众号。

用法：
    build_gallery.py <样张目录> [-o 输出.html] [--title 标题]

样张目录里的文件按文件名排序，标签取文件名去掉开头的 `01-` 这类序号前缀，
所以 `01-摸鱼绿.html` 会显示成「01 · 摸鱼绿」。
"""

import argparse
import os
import re
import sys

# Windows 控制台默认 cp936 时，中文输出会抛 UnicodeEncodeError；强制 UTF-8。
for _stream in (sys.stdout, sys.stderr, sys.stdin):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: #F4F4F5;
    font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
    color: #3F3F46;
  }
  .gzh-note {
    max-width: 677px; margin: 0 auto; padding: 28px 12px 4px;
    font-size: 13px; line-height: 1.8; color: #71717A;
    border-bottom: 1px solid #E4E4E7;
  }
  .gzh-note strong { color: #27272A; font-weight: 600; }
  .gzh-item { background: #FFFFFF; max-width: 677px; margin: 0 auto 14px; padding: 30px 0 6px; }
  .gzh-label {
    margin: 0 0 22px; padding: 0 10px;
    font-size: 12px; letter-spacing: 2px; color: #A1A1AA; text-transform: none;
  }
  .gzh-label b { color: #27272A; font-weight: 600; letter-spacing: 1px; }
</style>
</head>
<body>

<p class="gzh-note"><strong>样张仅用于选主题。</strong>六套用的是同一段原文，正文一字未改，各套保留自己的字号与行高。定稿请出单主题全文——那个文件才带「复制到公众号」按钮，这个页面没有。</p>

{{BODY}}

</body>
</html>
"""

ITEM = """<section class="gzh-item">
  <p class="gzh-label"><b>{label}</b></p>
{body}
</section>"""


def label_of(filename):
    stem = os.path.splitext(os.path.basename(filename))[0]
    order = re.match(r"^(\d+)\s*[-_.·]?\s*", stem)
    if order:
        name = stem[order.end():]
        return f"{int(order.group(1)):02d} · {name}" if name else stem
    return stem


def main():
    ap = argparse.ArgumentParser(description="把多个主题样张拼成一个画廊页")
    ap.add_argument("directory", help="装着样张 html 碎片的目录")
    ap.add_argument("-o", "--output", help="输出文件，默认 <目录>/gallery.html")
    ap.add_argument("--title", default="主题样张画廊")
    args = ap.parse_args()

    if not os.path.isdir(args.directory):
        print(f"✗ 目录不存在: {args.directory}")
        sys.exit(1)

    files = sorted(
        os.path.join(args.directory, name)
        for name in os.listdir(args.directory)
        if name.lower().endswith(".html")
    )
    if not files:
        print(f"✗ {args.directory} 里没有 .html 样张")
        sys.exit(1)

    blocks = []
    for path in files:
        with open(path, encoding="utf-8") as f:
            body = f.read().strip()
        blocks.append(ITEM.format(label=label_of(path), body=body))

    html = TEMPLATE.replace("{{TITLE}}", args.title).replace("{{BODY}}", "\n\n".join(blocks))

    out = args.output or os.path.join(args.directory, "gallery.html")
    if not os.path.isdir(os.path.dirname(os.path.abspath(out))):
        os.makedirs(os.path.dirname(os.path.abspath(out)))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✓ 已生成画廊页: {out}")
    print(f"  共 {len(blocks)} 套主题，{os.path.getsize(out) // 1024} KB")
    for path in files:
        print(f"  · {label_of(path)}")


if __name__ == "__main__":
    main()
