#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把一篇 Markdown 排成三套公众号正文，并合成一个带「复制」按钮的预览页。

一次运行产出**一个 HTML 文件**，里面同时有：
  · 石墨极简 / 朱砂 / 青瓷 三套完整排版（同一份原文，正文一字不改）
  · 每套一个「复制这套」按钮，按 1 / 2 / 3 切换，按 0 全部对照
  · 逐套跑平台合规校验与文字保真校验，有问题直接非零退出

用法:
    python build_gzh.py 文章.md
    python build_gzh.py 文章.md -o gzh-output/文章slug --title "覆盖标题"
    python build_gzh.py 文章.md --styles graphite,celadon --fragments

依赖: 仅标准库。风格定义在同目录 gzh_themes.py。
"""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import sys
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher

for _stream in (sys.stdout, sys.stderr, sys.stdin):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import gzh_themes as themes  # noqa: E402
from validate_gzh_html import validate as validate_fragment  # noqa: E402

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
NOTE_RE = re.compile(r"^(?:参考资料|参考来源|资料来源|数据来源)[：:]")
REFERENCE_HEADINGS = {
    "参考文献", "参考资料", "引用文献", "参考书目", "主要参考文献",
    "references", "bibliography", "workscited",
}
REF_BRACKET_RE = re.compile(r"^\\?\[\s*(\d{1,3})\s*\\?\]\s*[.、:：]?\s*")
REF_WIDE_BRACKET_RE = re.compile(
    r"^[［【（(]\s*(\d{1,3})\s*[］】）)]\s*[.、:：]?\s*")
REF_NUMBER_RE = re.compile(r"^(\d{1,3})\s*[.．、)）]\s+")
REF_ENTRY_BOUNDARY_RE = re.compile(r"\\?\[\s*\d{1,3}\s*\\?\]\s+")
REF_URL_RE = re.compile(
    r"https?://[A-Za-z0-9\-._~:/?#\[\]@!$&'()+,;=%]+", re.I)
REF_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})\s*([^`\s]*)\s*$")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
HEADING_CJK_RE = re.compile(r"^\s{0,3}(#{1,6})(?=[\u3400-\u9fff])(.*?)\s*#*\s*$")
HR_RE = re.compile(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$")
UL_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
OL_RE = re.compile(r"^(\s*)(\d{1,3})[.)]\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?\s*$")
IMAGE_LINE_RE = re.compile(
    r"^\s*!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\s*\)\s*$")
HTML_IMG_RE = re.compile(
    r"<img\b[^>]*?\bsrc\s*=\s*[\"']?([^\"'\s>]+)[\"']?[^>]*>", re.I)
TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")
ENTITY_RE = re.compile(
    r"&(?:[A-Za-z][A-Za-z0-9]{1,31}|#\d{1,7}|#x[0-9A-Fa-f]{1,6});")

INLINE_RE = re.compile(
    r"(?P<code>`[^`\n]+`)"
    r"|(?P<img>!\[[^\]]*\]\([^)\n]+\))"
    r"|(?P<link>\[[^\]]+\]\([^)\n]+\))"
    r"|(?P<cite>\\?\[\s*\d{1,3}(?:\s*[,，、;；\-–—~～]\s*\d{1,3})*\s*\\?\])"
    r"|(?P<strong>\*\*(?!\s).+?(?<!\s)\*\*|__(?!\s).+?(?<!\s)__)"
    r"|(?P<strike>~~(?!\s).+?(?<!\s)~~)"
    r"|(?P<mark>==(?!\s).+?(?<!\s)==)"
    r"|(?P<em>\*(?!\s)[^*\n]+?(?<!\s)\*|_(?!\s)[^_\n]+?(?<!\s)_)"
    r"|(?P<u><u>(?P<u_inner>.*?)</u>)"
    r"|(?P<b><(?:strong|b)>(?P<b_inner>.*?)</(?:strong|b)>)"
    r"|(?P<i><(?:em|i)>(?P<i_inner>.*?)</(?:em|i)>)"
    r"|(?P<br><br\s*/?>)"
    r"|(?P<a><a\b[^>]*>(?P<a_inner>.*?)</a>)",
    re.I | re.S)


# ══════════════════════════════════════════════════════════════════
# 1. Markdown 解析
# ══════════════════════════════════════════════════════════════════

@dataclass
class Item:
    marker: str
    text: str
    level: int = 0


@dataclass
class Block:
    kind: str
    text: str = ""
    level: int = 0
    paras: list[str] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)
    header: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    aligns: list[str] = field(default_factory=list)
    src: str = ""
    alt: str = ""


def strip_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return text
    for i in range(1, min(len(lines), 40)):
        if lines[i].strip() in ("---", "..."):
            head = "\n".join(lines[1:i])
            if re.search(r"^\s*[A-Za-z_][\w-]*\s*:", head, re.M):
                return "\n".join(lines[i + 1:])
            break
    return text


def join_lines(parts: list[str]) -> str:
    """把软换行拼成一段：中文直接接上，英文单词之间补一个空格。"""
    out = ""
    for raw in parts:
        hard = raw.endswith("  ") or raw.rstrip().endswith("\\")
        line = raw.rstrip()
        if line.endswith("\\"):
            line = line[:-1]
        line = line.strip()
        if not line:
            continue
        if out:
            if hard:
                out += "\n"
            elif _needs_space(out, line):
                out += " "
        out += line
    return out


def _needs_space(left: str, right: str) -> bool:
    if not left or not right:
        return False
    a, b = left[-1], right[0]
    return bool(re.match(r"[A-Za-z0-9]", a) and re.match(r"[A-Za-z0-9]", b))


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [c.strip().replace("\\|", "|") for c in cells]


def table_aligns(sep: str) -> list[str]:
    aligns = []
    for cell in split_row(sep):
        cell = cell.strip()
        if cell.startswith(":") and cell.endswith(":"):
            aligns.append("center")
        elif cell.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def heading_match(line: str):
    m = HEADING_RE.match(line)
    if m:
        return len(m.group(1)), m.group(2).strip()
    m = HEADING_CJK_RE.match(line)
    if m:
        return len(m.group(1)), m.group(2).strip()
    return None


def list_match(line: str):
    m = UL_RE.match(line)
    if m:
        indent = len(m.group(1).expandtabs(2))
        return indent, "·", m.group(2).strip()
    m = OL_RE.match(line)
    if m:
        indent = len(m.group(1).expandtabs(2))
        return indent, f"{m.group(2)}.", m.group(3).strip()
    return None


def is_block_start(lines: list[str], i: int) -> bool:
    line = lines[i]
    if not line.strip():
        return True
    if FENCE_RE.match(line) or heading_match(line) or HR_RE.match(line):
        return True
    if IMAGE_LINE_RE.match(line) or list_match(line) or line.lstrip().startswith(">"):
        return True
    if "|" in line and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
        return True
    return False


def convert_html_images(raw: str) -> str:
    """把正文里的 <img> 转成 Markdown 图片；代码围栏内原样保留。"""
    lines = raw.split("\n")
    out: list[str] = []
    fence = ""
    for line in lines:
        m = FENCE_RE.match(line)
        if not fence and m:
            fence = m.group(1)
            out.append(line)
            continue
        if fence:
            if re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{"
                        + str(len(fence)) + r",}\s*$", line):
                fence = ""
            out.append(line)
            continue
        out.append(replace_imgs_outside_code(line))
    return "\n".join(out)


def replace_imgs_outside_code(line: str) -> str:
    parts = re.split(r"(`[^`]*`)", line)
    return "".join(
        part if part.startswith("`") else
        HTML_IMG_RE.sub(lambda mm: f"![]({mm.group(1)})", part)
        for part in parts
    )


def is_reference_heading(text: str) -> bool:
    key = re.sub(r"[\s:：]+", "", plain_inline(text)).lower()
    return key in REFERENCE_HEADINGS


def split_reference_marker(text: str) -> tuple[str, str]:
    """拆出参考文献编号，统一成 [n]；正文一字不动。"""
    s = text.strip()
    for rx in (REF_BRACKET_RE, REF_WIDE_BRACKET_RE, REF_NUMBER_RE):
        m = rx.match(s)
        if m and m.end() < len(s):
            return f"[{m.group(1)}]", s[m.end():].strip()
    return "", s


def split_reference_paragraph(text: str) -> list[str]:
    """无空行分隔的 [1] … [2] … 段落，按编号边界拆成多条。"""
    starts = [m.start() for m in REF_ENTRY_BOUNDARY_RE.finditer(text)
              if m.start() == 0 or text[m.start() - 1] in " \t\n。；;"]
    if len(starts) < 2 or starts[0] != 0:
        return [text]
    pieces: list[str] = []
    for k, pos in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(text)
        piece = text[pos:end].strip()
        if piece:
            pieces.append(piece)
    return pieces or [text]


def extract_references(blocks: list[Block]) -> list[Block]:
    """把「参考文献 / References」章节收成一个语义块，交给主题单独排版。"""
    out: list[Block] = []
    current: Block | None = None
    for b in blocks:
        if b.kind == "heading" and is_reference_heading(b.text):
            current = Block(kind="references", level=b.level, text=b.text)
            out.append(current)
            continue
        if current is not None:
            if b.kind == "para" and b.text.strip():
                for piece in split_reference_paragraph(b.text):
                    marker, body = split_reference_marker(piece)
                    current.items.append(Item(marker=marker, text=body))
                continue
            if b.kind == "list" and b.items:
                for item in b.items:
                    marker, body = item.marker, item.text
                    inner_marker, inner_body = split_reference_marker(item.text)
                    if item.marker == "·" and inner_marker:
                        marker, body = inner_marker, inner_body
                    current.items.append(Item(marker=marker, text=body))
                continue
            current = None
        out.append(b)
    return out


def parse_markdown(raw: str) -> list[Block]:
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    # 富文本里常见的 <img> 先转成 Markdown 图片，后面的解析与保真检查就统一了
    raw = convert_html_images(raw)
    lines = strip_frontmatter(raw).split("\n")
    n = len(lines)
    blocks: list[Block] = []
    i = 0
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        m = FENCE_RE.match(line)
        if m:
            fence, _lang = m.group(1), m.group(2)
            close = re.compile(r"^\s{0,3}" + re.escape(fence[0]) + r"{" + str(len(fence)) + r",}\s*$")
            j = i + 1
            code: list[str] = []
            while j < n and not close.match(lines[j]):
                code.append(lines[j].expandtabs(4).rstrip("\r"))
                j += 1
            blocks.append(Block(kind="code", lines=code))
            i = j + 1
            continue

        hm = heading_match(line)
        if hm:
            level, text = hm
            blocks.append(Block(kind="heading", level=level, text=text))
            i += 1
            continue

        # setext: 上一行 + === / ---
        if i + 1 < n and line.strip() and not is_block_start([line], 0):
            under = lines[i + 1].strip()
            if re.match(r"^={3,}$", under):
                blocks.append(Block(kind="heading", level=1, text=line.strip()))
                i += 2
                continue
            if re.match(r"^-{3,}$", under):
                blocks.append(Block(kind="heading", level=2, text=line.strip()))
                i += 2
                continue

        if HR_RE.match(line):
            blocks.append(Block(kind="hr"))
            i += 1
            continue

        im = IMAGE_LINE_RE.match(line)
        if im:
            blocks.append(Block(kind="image", src=im.group(2), alt=im.group(1)))
            i += 1
            continue

        if "|" in line and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]):
            header = split_row(line)
            aligns = table_aligns(lines[i + 1])
            rows: list[list[str]] = []
            j = i + 2
            while j < n and lines[j].strip() and "|" in lines[j]:
                rows.append(split_row(lines[j]))
                j += 1
            blocks.append(Block(kind="table", header=header, rows=rows, aligns=aligns))
            i = j
            continue

        if line.lstrip().startswith(">"):
            raw_quote: list[str] = []
            while i < n and (lines[i].lstrip().startswith(">")
                             or (not lines[i].strip() and i + 1 < n
                                 and lines[i + 1].lstrip().startswith(">"))):
                q = lines[i].lstrip()
                if q.startswith(">"):
                    q = q[1:]
                    if q.startswith(" "):
                        q = q[1:]
                raw_quote.append(q)
                i += 1
            paras, cur = [], []
            for q in raw_quote:
                if q.strip():
                    cur.append(q)
                elif cur:
                    paras.append(join_lines(cur))
                    cur = []
            if cur:
                paras.append(join_lines(cur))
            if paras:
                blocks.append(Block(kind="quote", paras=paras))
            continue

        if list_match(line):
            items: list[Item] = []
            while i < n:
                lm = list_match(lines[i])
                if lm:
                    indent, marker, text = lm
                    items.append(Item(marker=marker, text=text, level=min(indent // 2, 2)))
                    i += 1
                    continue
                if not lines[i].strip():
                    break
                if items and (lines[i].startswith("  ") or lines[i].startswith("\t")):
                    cont = lines[i].strip()
                    items[-1].text = join_lines([items[-1].text, cont])
                    i += 1
                    continue
                break
            if items:
                blocks.append(Block(kind="list", items=items))
            continue

        # 普通段落
        para = [line]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(lines, i):
            para.append(lines[i])
            i += 1
        blocks.append(Block(kind="para", text=join_lines(para)))

    return extract_references(blocks)


# ══════════════════════════════════════════════════════════════════
# 2. 正文清洗：标点、空白、转义
# ══════════════════════════════════════════════════════════════════

HALF = {",": "，", ";": "；", "!": "！", "?": "？"}


def normalize_punct(text: str) -> str:
    if not CJK.search(text):
        return text
    t = text
    # 省略号
    t = re.sub(r"(?<=[\u4e00-\u9fff])\s*\.{3,}\s*", "……", t)
    t = re.sub(r"(?<=[\u4e00-\u9fff])\s*…+\s*", "……", t)
    # 半角标点 → 全角（前一个字是中文）
    def repl(m):
        return HALF[m.group(1)]
    t = re.sub(r"(?<=[\u4e00-\u9fff])[ \t]*([,;!?])[ \t]*", repl, t)
    # 冒号（排除 :: 和 ://）
    t = re.sub(r"(?<=[\u4e00-\u9fff])[ \t]*:(?![:/])[ \t]*", "：", t)
    # 句号（排除 2.0 这类小数）
    t = re.sub(r"(?<=[\u4e00-\u9fff])[ \t]*\.(?![\d.])[ \t]*", "。", t)
    # 括号成对
    t = _normalize_parens(t)
    # 双引号成对
    if t.count('"') % 2 == 0:
        out, opening = [], True
        for idx, ch in enumerate(t):
            if ch == '"':
                out.append("“" if opening else "”")
                opening = not opening
            else:
                out.append(ch)
        t = "".join(out)
    # 英文撇号 / 单引号
    t = re.sub(r"(?<=[A-Za-z])'(?=[A-Za-z])", "’", t)
    if t.count("'") % 2 == 0 and t.count("'") >= 2:
        out, opening = [], True
        for ch in t:
            if ch == "'":
                out.append("‘" if opening else "’")
                opening = not opening
            else:
                out.append(ch)
        t = "".join(out)
    # 全角标点旁的空白
    t = re.sub(r"[ \t]+([，。；：！？、）】》」』])", r"\1", t)
    t = re.sub(r"([（【《「『])[ \t]+", r"\1", t)
    t = re.sub(r"([，。；：！？、])[ \t]+(?=[\u4e00-\u9fff])", r"\1", t)
    # 落单的引号也收成中文引号，避免公众号里出现半角引号
    t = t.replace('"', "”").replace("'", "’")
    return t


def _normalize_parens(text: str) -> str:
    out = list(text)
    stack: list[int] = []
    for idx, ch in enumerate(text):
        if ch == "(":
            prev = text[idx - 1] if idx > 0 else ""
            nxt = text[idx + 1] if idx + 1 < len(text) else ""
            if CJK.search(prev) or CJK.search(nxt):
                stack.append(idx)
        elif ch == ")" and stack:
            start = stack.pop()
            inner = text[start + 1:idx]
            if "://" in inner or "www." in inner:
                continue
            out[start] = "（"
            out[idx] = "）"
    return "".join(out)


def escape_text(text: str) -> str:
    """转义 HTML，但保留原文里写好的 HTML 实体，避免 &amp; 二次转义。"""
    out, pos = [], 0
    for m in ENTITY_RE.finditer(text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        out.append(m.group(0))
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def strip_tags(text: str) -> str:
    return TAG_RE.sub("", text)


def text_node(raw: str) -> str:
    if not raw:
        return ""
    pieces = raw.split("\n")
    rendered = []
    for piece in pieces:
        if piece == "":
            rendered.append("")
            continue
        piece = normalize_punct(strip_tags(piece))
        rendered.append(themes.leaf(escape_text(piece)))
    return "<br>".join(p for p in rendered if p)


def render_inline(text: str, theme) -> str:
    if not text:
        return ""
    out: list[str] = []
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            out.append(text_node(text[pos:m.start()]))
        if m.group("code") is not None:
            code = m.group("code")[1:-1]
            out.append(theme.inline_code(escape_text(code)))
        elif m.group("img") is not None:
            src, alt = _split_image(m.group("img"))
            if src:
                out.append(theme.inline_image(html.escape(src, quote=True),
                                              html.escape(alt, quote=True)))
        elif m.group("link") is not None:
            label = re.match(r"\[([^\]]+)\]", m.group("link"))
            out.append(render_inline(label.group(1) if label else "", theme))
        elif m.group("cite") is not None:
            marker = m.group("cite").replace("\\[", "[").replace("\\]", "]")
            out.append(theme.cite(marker))
        elif m.group("strong") is not None:
            inner = m.group("strong")
            inner = inner[2:-2] if inner.startswith("**") or inner.startswith("__") else inner
            out.append(theme.strong(render_inline(inner, theme)))
        elif m.group("strike") is not None:
            out.append(theme.strike(render_inline(m.group("strike")[2:-2], theme)))
        elif m.group("mark") is not None:
            out.append(theme.mark(render_inline(m.group("mark")[2:-2], theme)))
        elif m.group("em") is not None:
            inner = m.group("em")
            out.append(theme.em(render_inline(inner[1:-1], theme)))
        elif m.group("u") is not None:
            out.append(theme.strong(render_inline(m.group("u_inner"), theme)))
        elif m.group("b") is not None:
            out.append(theme.strong(render_inline(m.group("b_inner"), theme)))
        elif m.group("i") is not None:
            out.append(theme.em(render_inline(m.group("i_inner"), theme)))
        elif m.group("a") is not None:
            out.append(render_inline(m.group("a_inner"), theme))
        elif m.group("br") is not None:
            out.append("<br>")
        pos = m.end()
    if pos < len(text):
        out.append(text_node(text[pos:]))
    return "".join(out)


def _split_image(token: str) -> tuple[str, str]:
    m = re.match(r"!\[([^\]]*)\]\(\s*([^)\s]+)", token)
    if not m:
        return "", ""
    return m.group(2), m.group(1)


# ══════════════════════════════════════════════════════════════════
# 3. 组装
# ══════════════════════════════════════════════════════════════════

def escape_code_line(line: str) -> str:
    left = len(line) - len(line.lstrip(" "))
    body = html.escape(line[left:], quote=False)
    return "&nbsp;" * left + body


def _trim_url(url: str) -> str:
    """把 URL 末尾误吞的句读 / 不成对括号还给正文。"""
    end = len(url)
    while end and url[end - 1] in ".,;:!?，。；：！？、":
        end -= 1
    pairs = {")": "(", "]": "[", "}": "{"}
    while end and url[end - 1] in pairs:
        closer = url[end - 1]
        if url[:end].count(closer) > url[:end].count(pairs[closer]):
            end -= 1
        else:
            break
    return url[:end]


def render_reference_inline(text: str, theme) -> str:
    """参考文献条目：保留 Markdown 行内样式，裸 URL 独占一行并可断行。"""
    out: list[str] = []
    pos = 0
    while pos < len(text):
        link = REF_MD_LINK_RE.search(text, pos)
        url = REF_URL_RE.search(text, pos)
        if link is not None and (url is None or link.start() <= url.start()):
            prefix = text[pos:link.start()].rstrip()
            if prefix:
                out.append(render_inline(prefix, theme))
            out.append(render_inline(link.group(1), theme))
            out.append("<br>")
            out.append(theme.reference_url(link.group(2)))
            pos = link.end()
            continue
        if url is not None:
            clean = _trim_url(url.group(0))
            if not clean:
                break
            prefix = text[pos:url.start()].rstrip()
            if prefix:
                out.append(render_inline(prefix, theme))
            if out and not out[-1].endswith("<br>"):
                out.append("<br>")
            out.append(theme.reference_url(clean))
            pos = url.start() + len(clean)
            continue
        break
    if pos < len(text):
        out.append(render_inline(text[pos:], theme))
    return "".join(out)


def render_blocks(blocks: list[Block], theme, with_title: bool) -> str:
    parts: list[str] = []
    title_done = False
    for b in blocks:
        if b.kind == "heading":
            inner = render_inline(b.text, theme)
            if b.level == 1 and not title_done:
                title_done = True
                if with_title:
                    parts.append(theme.title(inner))
                continue
            parts.append(theme.h2(inner) if b.level <= 2 else theme.h3(inner))
        elif b.kind == "para":
            if b.text.strip():
                if len(b.text) <= 300 and NOTE_RE.match(b.text):
                    parts.append(theme.note(render_inline(b.text, theme)))
                else:
                    parts.append(theme.paragraph(render_inline(b.text, theme)))
        elif b.kind == "references":
            items = [(item.marker, render_reference_inline(item.text, theme))
                     for item in b.items]
            parts.append(theme.references(render_inline(b.text, theme), items))
        elif b.kind == "quote":
            paras = [render_inline(p, theme) for p in b.paras if p.strip()]
            if paras:
                parts.append(theme.quote(paras))
        elif b.kind == "list":
            for item in b.items:
                parts.append(theme.list_item(item.marker,
                                             render_inline(item.text, theme),
                                             item.level))
        elif b.kind == "code":
            parts.append(theme.code([escape_code_line(line) for line in b.lines]))
        elif b.kind == "table":
            header = [render_inline(c, theme) for c in b.header]
            rows = [[render_inline(c, theme) for c in row] for row in b.rows]
            parts.append(theme.table(header, rows, b.aligns))
        elif b.kind == "image":
            parts.append(theme.image(html.escape(b.src, quote=True),
                                     html.escape(b.alt, quote=True)))
        elif b.kind == "hr":
            parts.append(theme.divider())
    return theme.container("\n".join(parts))


def plain_inline(text: str) -> str:
    """把行内 Markdown / HTML 还原成纯文字，用于保真比对与标题展示。"""
    t = text
    t = re.sub(r"!\[[^\]]*\]\([^)\n]+\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)\n]+\)", r"\1", t)
    t = re.sub(r"`([^`\n]+)`", r"\1", t)
    t = re.sub(r"<br\s*/?>", "", t, flags=re.I)
    t = TAG_RE.sub("", t)
    t = re.sub(r"\*\*|__|~~|==", "", t)
    t = re.sub(r"(?<!\*)\*(?!\*)", "", t)
    t = html.unescape(t)
    return t


def plain_reference_inline(text: str) -> str:
    """参考文献保真基准：Markdown 链接在文献表里会同时展示题名与 URL。"""
    text = REF_MD_LINK_RE.sub(
        lambda m: m.group(1) + " " + m.group(2), text)
    return plain_inline(text)


def article_title(blocks: list[Block]) -> str:
    for b in blocks:
        if b.kind == "heading" and b.level == 1:
            return plain_inline(b.text)
    for b in blocks:
        if b.kind == "para" and b.text:
            return plain_inline(b.text)[:40]
    return ""


def expected_text(blocks: list[Block], with_title: bool) -> str:
    out: list[str] = []
    title_done = False
    for b in blocks:
        if b.kind == "heading":
            if b.level == 1 and not title_done:
                title_done = True
                if with_title:
                    out.append(plain_inline(b.text))
                continue
            out.append(plain_inline(b.text))
        elif b.kind == "para":
            out.append(plain_inline(b.text))
        elif b.kind == "references":
            out.append(plain_inline(b.text))
            for item in b.items:
                out.append((item.marker or "") + plain_reference_inline(item.text))
        elif b.kind == "quote":
            out.extend(plain_inline(p) for p in b.paras)
        elif b.kind == "list":
            for item in b.items:
                out.append(item.marker + plain_inline(item.text))
        elif b.kind == "code":
            out.extend(b.lines)
        elif b.kind == "table":
            out.extend(plain_inline(c) for c in b.header)
            for row in b.rows:
                out.extend(plain_inline(c) for c in row)
        # image / hr 不产生文字
    return "\n".join(out)


def actual_text(fragment: str) -> str:
    text = re.sub(r"<[^>]*>", "", fragment)
    return html.unescape(text)


def fidelity_key(text: str) -> str:
    text = html.unescape(text)
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[^0-9A-Za-z\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", "",
                  text).lower()


def fidelity_report(expected: str, actual: str) -> tuple[float, str]:
    a, b = fidelity_key(expected), fidelity_key(actual)
    if a == b:
        return 1.0, ""
    ratio = SequenceMatcher(None, a, b).ratio()
    sm = SequenceMatcher(None, a, b)
    detail = ""
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        detail = (f"原文「{a[max(0, i1 - 12):i1]}"
                  f"⟦{a[i1:i2][:40]}⟧{a[i2:i2 + 12]}」"
                  f" → 产物「{b[max(0, j1 - 12):j1]}"
                  f"⟦{b[j1:j2][:40]}⟧{b[j2:j2 + 12]}」")
        break
    return ratio, detail


def stats(blocks: list[Block]) -> dict[str, int]:
    text = expected_text(blocks, with_title=True)
    cjk = len(CJK.findall(text))
    words = len(re.findall(r"[A-Za-z0-9]+", text))
    return {
        "chars": cjk + words,
        "paras": (sum(1 for b in blocks if b.kind in ("para", "quote", "list"))
                  + sum(len(b.items) for b in blocks if b.kind == "references")),
        "images": sum(1 for b in blocks if b.kind == "image"),
        "tables": sum(1 for b in blocks if b.kind == "table"),
        "codes": sum(1 for b in blocks if b.kind == "code"),
        "headings": sum(1 for b in blocks if b.kind in ("heading", "references")),
        "refs": sum(len(b.items) for b in blocks if b.kind == "references"),
    }


def safe_slug(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", name).strip().strip(".")
    name = re.sub(r"\s+", " ", name)
    return (name or "article")[:60]


def prepare_local_images(blocks: list[Block], source_dir: str,
                         outdir: str) -> tuple[int, int]:
    """把文中相对路径的本地图片复制到 <outdir>/assets/，预览页才显示得出来。

    返回 (找到并复制的张数, 找不到的张数)。公众号不会读取本地路径，
    复制到后台后仍需重新上传——预览页脚会提示。
    """
    asset_dir = os.path.join(outdir, "assets")
    copied = 0
    missing = 0
    used: dict[str, str] = {}
    for block in blocks:
        if block.kind != "image":
            continue
        src = block.src
        if not re.match(r"^[A-Za-z]:[\\/]", src) and re.match(
                r"^(?:[a-zA-Z][\w+.-]*:|//|#)", src):
            continue
        path = os.path.normpath(os.path.join(source_dir, src))
        if not os.path.isfile(path):
            missing += 1
            continue
        if path not in used:
            os.makedirs(asset_dir, exist_ok=True)
            base = re.sub(r"[^\w.-]", "-", os.path.basename(path)) or "image"
            name = f"{len(used) + 1:02d}-{base}"
            shutil.copyfile(path, os.path.join(asset_dir, name))
            used[path] = name
            copied += 1
        block.src = f"assets/{used[path]}"
    return copied, missing


# ══════════════════════════════════════════════════════════════════
# 4. 预览页
# ══════════════════════════════════════════════════════════════════

def render_tabs(selected: list) -> str:
    out = []
    for idx, t in enumerate(selected):
        active = " is-active" if idx == 0 else ""
        out.append(
            f'<button class="tab{active}" type="button" role="tab" '
            f'data-target="{t.key}" aria-selected="{"true" if idx == 0 else "false"}">'
            f'<span class="tab-dot" style="background:{t.accent};"></span>'
            f'<span class="tab-idx">0{idx + 1}</span>'
            f'<span class="tab-name">{html.escape(t.name)}</span></button>'
        )
    if len(selected) >= 2:
        out.append(
            '<button class="tab tab-compare" type="button" role="tab" '
            'data-target="all" aria-selected="false">'
            '<span class="tab-rule"></span>'
            '<span class="tab-name">全部对照</span></button>'
        )
    return "".join(out)


def render_panel(t: "themes.Theme", fragment: str, idx: int) -> str:
    return (
        f'<article class="panel" data-panel="{t.key}" '
        f'data-name="{html.escape(t.name, quote=True)}" id="panel-{t.key}">'
        '<div class="panel-head"><div class="ph-left">'
        f'<span class="ph-idx">0{idx + 1}</span>'
        f'<div class="ph-titles"><h2 class="ph-name">{html.escape(t.name)}'
        f'<span class="ph-en">{t.key.upper()}</span></h2>'
        f'<p class="ph-tagline">{html.escape(t.tagline)}</p></div>'
        '</div><div class="ph-right">'
        f'<span class="ph-use">{html.escape(" · ".join(t.use_cases))}</span>'
        f'<button class="copy" type="button" data-copy="{t.key}">复制这套</button>'
        '</div></div>'
        f'<div class="paper" style="background:{t.paper};">'
        f'<div class="article">{fragment}</div>'
        '</div></article>'
    )


def render_fragments(selected: list, fragments: dict[str, str]) -> str:
    out = []
    for t in selected:
        body = fragments[t.key]
        if "</script" in body.lower():
            raise SystemExit("片段里出现了 </script，无法内嵌到预览页")
        out.append(
            f'<script type="text/plain" id="frag-{t.key}">{body}</script>')
    return "\n".join(out)


def render_template(template: str, values: dict[str, str]) -> str:
    def repl(m):
        return values.get(m.group(1), m.group(0))
    return re.sub(r"\{\{([A-Z_]+)\}\}", repl, template)


def title_html(title: str) -> str:
    """长标题在中文逗号/冒号处断行，避免把「以后」这类词拆开。

    只影响预览页刊头；正文一个字都不动，也不进入复制内容。
    """
    if len(title) < 18:
        return html.escape(title)
    best = None
    mid = len(title) / 2
    for cand in ("，", "：", "｜"):
        for m in re.finditer(re.escape(cand), title):
            score = abs(m.start() + 1 - mid)
            if 6 <= m.start() and len(title) - m.end() >= 6:
                if best is None or score < best[0]:
                    best = (score, m.start())
    if best is None:
        return html.escape(title)
    pos = best[1]
    left = title[:pos + 1]
    right = title[pos + 1:]
    return (f'{html.escape(left)}<br class="title-break">'
            f'{html.escape(right)}')


def write_preview(path: str, selected: list, fragments: dict[str, str],
                  title: str, stats_data: dict[str, int], template_path: str,
                  image_note: str = "") -> str:
    with open(template_path, encoding="utf-8") as f:
        template = f.read()
    meta = [f'{stats_data["chars"]:,} 字', f'{stats_data["paras"]} 段',
            f'{stats_data["headings"]} 个标题']
    if stats_data["images"]:
        meta.append(f'{stats_data["images"]} 张图')
    if stats_data["tables"]:
        meta.append(f'{stats_data["tables"]} 个表格')
    if stats_data["codes"]:
        meta.append(f'{stats_data["codes"]} 段代码')
    if stats_data.get("refs"):
        meta.append(f'{stats_data["refs"]} 条参考文献')
    meta.append("正文宽度 677px")
    meta_html = "".join(f'<span class="meta-item">{html.escape(m)}</span>' for m in meta)
    link = ""
    if len(selected) >= 2:
        link = "同一份原文，三套完整排版。按 <b>1 / 2 / 3</b> 切换，按 <b>0</b> 全部对照。"
        foot = "快捷键：<b>1 / 2 / 3</b> 切换，<b>0</b> 全部对照。"
        foot_note = "三套用同一份原文，文字一字未改；差别只在字号、行距、标题形态与强调色。"
    else:
        link = "同一份原文，一套完整排版。正文可直接复制。"
        foot = "点右上角「复制这套」即可。"
        foot_note = "正文与原文一致，文字一字未改。"
    page = render_template(template, {
        "TITLE": title_html(title),
        "TITLE_TEXT": html.escape(title),
        "PREVIEW_LABEL": "三风格排版预览" if len(selected) > 1 else "排版预览",
        "LEAD": link,
        "META": meta_html,
        "TABS": render_tabs(selected),
        "PANELS": "\n".join(render_panel(t, fragments[t.key], i)
                            for i, t in enumerate(selected)),
        "FRAGMENTS": render_fragments(selected, fragments),
        "FOOT_HINT": foot,
        "FOOT_NOTE": foot_note,
        "IMAGE_NOTE": image_note,
    })
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path


# ══════════════════════════════════════════════════════════════════
# 5. CLI
# ══════════════════════════════════════════════════════════════════

def main() -> int:
    ap = argparse.ArgumentParser(
        description="把 Markdown 排成三套公众号正文，并合成一个预览页")
    ap.add_argument("input", help="Markdown 文件路径")
    ap.add_argument("-o", "--outdir", help="输出目录，默认 gzh-output/<slug>")
    ap.add_argument("--title", help="覆盖文章标题（默认取第一个一级标题）")
    ap.add_argument("--with-title", action="store_true",
                    help="把文章标题也排进正文（默认不排，标题在公众号后台单独填）")
    ap.add_argument("--styles", default=",".join(themes.ORDER),
                    help="只排其中几套，逗号分隔，默认全排")
    ap.add_argument("--fragments", action="store_true",
                    help="额外把三套纯正文片段写到 fragments/ 目录")
    ap.add_argument("--allow-warnings", action="store_true",
                    help="校验出现 WARNING 也继续（默认 WARNING 也拦截）")
    ap.add_argument("--no-fidelity", action="store_true",
                    help="跳过文字保真检查")
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        print(f"✗ 找不到文件: {args.input}")
        return 1

    keys = [k.strip() for k in args.styles.split(",") if k.strip()]
    for k in keys:
        if k not in themes.THEMES:
            print(f"✗ 未知风格: {k}（可选: {', '.join(themes.ORDER)}）")
            return 1
    selected = [themes.THEMES[k] for k in themes.ORDER if k in keys]
    if not selected:
        print("✗ 至少要选一套风格")
        return 1

    with open(args.input, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    blocks = parse_markdown(raw)
    if not any(b.kind in ("para", "heading", "list", "quote", "table", "code",
                          "image", "references")
               for b in blocks):
        print("✗ 没有解析出任何正文内容")
        return 1

    title = args.title or article_title(blocks)
    stem = os.path.splitext(os.path.basename(args.input))[0]
    slug = safe_slug(stem)
    outdir = args.outdir or os.path.join("gzh-output", slug)
    os.makedirs(outdir, exist_ok=True)
    source_dir = os.path.dirname(os.path.abspath(args.input))
    local_images, missing_images = prepare_local_images(blocks, source_dir, outdir)
    if local_images:
        print(f"🖼  本地图片 {local_images} 张已复制到 {os.path.join(outdir, 'assets')}")
    if missing_images:
        print(f"⚠️  有 {missing_images} 张图片按原路径找不到，预览会显示损坏图")

    fragments: dict[str, str] = {}
    ok = True
    print(f"📐 排版：《{title or stem}》 · {len(selected)} 套风格\n")
    for t in selected:
        fragments[t.key] = render_blocks(blocks, t, args.with_title)
        errors, warnings, leaf_n = validate_fragment(fragments[t.key])
        print(f"── {t.name}（{t.key}）")
        print(f"   span leaf {leaf_n} 处")
        for e in errors:
            print(f"   ❌ {e}")
        for w in warnings:
            print(f"   ⚠️  {w}")
        if not errors and not warnings:
            print("   ✅ 平台合规：0 ERROR / 0 WARNING")
        if errors or (warnings and not args.allow_warnings):
            ok = False

    if not args.no_fidelity:
        expected = expected_text(blocks, args.with_title)
        for t in selected:
            ratio, detail = fidelity_report(expected, actual_text(fragments[t.key]))
            state = "✅" if ratio >= 0.995 else "❌"
            print(f"   {state} 文字保真 {ratio * 100:.2f}% · {t.name}")
            if ratio < 0.995:
                ok = False
                if detail:
                    print(f"      {detail}")

    if args.fragments:
        frag_dir = os.path.join(outdir, "fragments")
        os.makedirs(frag_dir, exist_ok=True)
        for t in selected:
            with open(os.path.join(frag_dir, f"{t.key}.html"), "w",
                      encoding="utf-8") as f:
                f.write(fragments[t.key])
        print(f"\n📄 正文片段：{os.path.join(frag_dir, '*.html')}")

    preview_name = f"{slug}_三风格预览.html" if len(selected) > 1 else f"{slug}_{selected[0].name}预览.html"
    preview_path = os.path.join(outdir, preview_name)
    template_path = os.path.join(HERE, "..", "assets", "preview-triple.html")
    image_note = ""
    if local_images:
        image_note += (f"<p>本篇有 <b>{local_images}</b> 张本地图片，已复制到 <b>assets/</b> 目录；"
                       "预览里可见，粘贴到公众号后需要重新上传。</p>")
    if missing_images:
        image_note += (f"<p>有 <b>{missing_images}</b> 张图片按原路径找不到，预览里会显示为损坏图，"
                       "请检查 Markdown 里的图片路径。</p>")
    write_preview(preview_path, selected, fragments, title or stem,
                  stats(blocks), template_path, image_note)

    size_kb = os.path.getsize(preview_path) / 1024
    print(f"\n📦 预览页：{preview_path}（{size_kb:.0f} KB）")
    print("   用系统浏览器打开 → 切换风格 → 点「复制这套」→ 公众号编辑器粘贴。")
    if not ok:
        print("\n❌ 有未通过项，先修再交付。")
        return 1
    print("\n✅ 三套排版全部通过：平台合规 + 文字保真。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
