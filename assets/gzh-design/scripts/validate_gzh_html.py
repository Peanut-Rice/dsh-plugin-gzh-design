#!/usr/bin/env python3
"""微信公众号 HTML 合规校验器。

把 SKILL.md 里"必须遵守的平台限制"从模型自觉变成确定性兜底。
排版生成后必跑：检查禁用标签/属性/样式，并核查文字节点是否用
<span leaf=""> 包裹（公众号编辑器粘贴后保持样式的关键）。

用法:
    validate_gzh_html.py <file.html>
    validate_gzh_html.py --stdin < file.html

退出码: 1 = 有 ERROR（会被公众号过滤或粘贴后样式丢失）; 0 = 通过。
"""

import argparse
import re
import sys
from html.parser import HTMLParser

# Windows 控制台默认 cp936 时，中文/emoji 报告会抛 UnicodeEncodeError；强制 UTF-8。
for _stream in (sys.stdout, sys.stderr, sys.stdin):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

# (正则, 级别, 说明) —— ERROR 会被公众号编辑器过滤掉或导致样式失效
FORBIDDEN = [
    (re.compile(r"<style[\s>]", re.I), "ERROR", "<style> 标签会被过滤，样式必须内联"),
    (re.compile(r"<script[\s>]", re.I), "ERROR", "<script> 标签会被过滤"),
    (re.compile(r"</?div[\s>]", re.I), "ERROR", "<div> 会被改写，请用 <section>"),
    (re.compile(r"<link[\s>]", re.I), "ERROR", "外部 <link>（CSS/字体）会被过滤"),
    (re.compile(r"\sclass\s*=", re.I), "ERROR", "class 属性会被剥离，请用内联 style"),
    (re.compile(r"\sid\s*=", re.I), "ERROR", "id 属性会被剥离"),
    (re.compile(r"position\s*:\s*(fixed|absolute|sticky)", re.I), "ERROR",
     "position fixed/absolute/sticky 不被支持"),
    (re.compile(r"float\s*:", re.I), "ERROR", "float 不被支持"),
    (re.compile(r"@media", re.I), "ERROR", "@media 媒体查询不被支持"),
    (re.compile(r"@keyframes", re.I), "ERROR", "@keyframes 动画不被支持"),
    (re.compile(r"@import", re.I), "ERROR", "@import 不被支持"),
    (re.compile(r"display\s*:\s*grid", re.I), "ERROR", "display:grid 不被支持，请用 flex"),
    (re.compile(r"var\s*\(\s*--", re.I), "ERROR", "CSS 变量 var(--x) 不被支持，请写死值"),
    (re.compile(r"url\s*\(\s*['\"]?https?://[^)]*\.(woff2?|ttf|otf|eot)", re.I),
     "ERROR", "外部字体不被支持"),
]

CJK = re.compile(r"[一-鿿㐀-䶿]")
SKIP_TAGS = {"head", "title", "style", "script"}  # 不参与公众号正文粘贴的区域
# 中文字后紧跟半角逗号/分号/叹号/问号（应改全角）；只查"中文在前"避免中英混排误伤
HALF_PUNCT = re.compile(r"[一-鿿㐀-䶿][,;!?]")
ASCII_QUOTE = re.compile(r"[\"']")
# 代码区特征：等宽字体或 white-space:pre —— 其内半角符号是正常的
CODE_STYLE = re.compile(r"monospace|white-space\s*:\s*pre|courier|consolas|sf mono", re.I)
# 只检查内联背景声明，跳过 CSS 注释、字符串和图片 URL 中的示例文字。
CSS_NON_FUNCTION = re.compile(
    r"/\*.*?\*/|url\(\s*(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|(?:\\.|[^)])*)\s*\)"
    r"|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", re.I | re.S)
GRADIENT_BACKGROUND = re.compile(
    r"(?:^|;)\s*background(?:-image)?\s*:[^;]*\b"
    r"(?:repeating-)?(?:linear|radial|conic)-gradient\s*\(", re.I)
# 公众号预检会把很小的行高提示为「行高异常」；上标等行内元素应继承段落行高。
LINE_HEIGHT_DECL = re.compile(r"(?:^|;)\s*line-height\s*:\s*([^;]+)", re.I)
LINE_HEIGHT_NUMBER = re.compile(
    r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(%|px|pt|em|rem)?$", re.I)
MIN_LINE_HEIGHT = {"": 1.2, "em": 1.2, "rem": 1.2, "%": 120, "px": 12, "pt": 9}
# 预览页里内嵌的正文片段：<script type="text/plain" id="frag-graphite">…</script>
PREVIEW_FRAGMENT = re.compile(
    r'<script\b[^>]*\bid="frag-([^"]+)"[^>]*>(.*?)</script>', re.I | re.S)


def is_small_line_height(value):
    """数值行高 <1.2、百分比 <120% 或绝对行高 <12px 时视为过小。"""
    token = value.strip()
    if token.lower().endswith("!important"):
        token = token[:-len("!important")].strip()
    match = LINE_HEIGHT_NUMBER.fullmatch(token)
    if not match:
        return False  # normal / inherit / calc(...) 等不做数值判断
    number = float(match.group(1))
    if number <= 0:
        return True
    return number < MIN_LINE_HEIGHT[(match.group(2) or "").lower()]


class LeafChecker(HTMLParser):
    """检查每个非空文本节点是否处于 <span leaf> 内。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []           # [(tag, is_leaf, is_code)]
        self.leaf_depth = 0       # 处于 span[leaf] 内的嵌套计数
        self.code_depth = 0       # 处于代码区（等宽/pre）内的嵌套计数
        self.span_leaf_count = 0  # 全文 span leaf 总数
        self.unwrapped = []       # (文本片段, 父标签) —— 未被 leaf 包裹的中文文本
        self.half_punct = []      # 正文里疑似半角标点的片段
        self.gradient_backgrounds = []  # (行, 列, 标签) —— 内联渐变背景
        self.small_line_heights = []    # (行, 列, 标签, 值) —— 过小的内联行高

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        style = ad.get("style", "") or ""
        if tag not in SKIP_TAGS and not any(t in SKIP_TAGS for t, _, _ in self.stack):
            css = CSS_NON_FUNCTION.sub("", style)
            if GRADIENT_BACKGROUND.search(css):
                line, col = self.getpos()
                self.gradient_backgrounds.append((line, col + 1, tag))
            for hit in LINE_HEIGHT_DECL.finditer(css):
                value = hit.group(1).strip()
                if is_small_line_height(value):
                    line, col = self.getpos()
                    self.small_line_heights.append((line, col + 1, tag, value))
        is_leaf = tag == "span" and "leaf" in ad
        is_code = bool(CODE_STYLE.search(style))
        if is_leaf:
            self.span_leaf_count += 1
            self.leaf_depth += 1
        if is_code:
            self.code_depth += 1
        self.stack.append((tag, is_leaf, is_code))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for _, was_leaf, was_code in self.stack[i:]:
                    if was_leaf:
                        self.leaf_depth -= 1
                    if was_code:
                        self.code_depth -= 1
                del self.stack[i:]
                break

    def handle_data(self, data):
        text = data.strip()
        if not text or not CJK.search(text):
            return
        if any(t in SKIP_TAGS for t, _, _ in self.stack):
            return  # <head>/<title>/<style>/<script> 内文字不进公众号正文
        if self.leaf_depth == 0:
            parent = self.stack[-1][0] if self.stack else "(root)"
            snippet = text[:24] + ("…" if len(text) > 24 else "")
            self.unwrapped.append((snippet, parent))
        if self.code_depth == 0 and (HALF_PUNCT.search(text)
                                     or ASCII_QUOTE.search(text)):
            snippet = text[:24] + ("…" if len(text) > 24 else "")
            self.half_punct.append(snippet)


def validate(html, name="<input>"):
    errors, warnings = [], []

    for rx, level, msg in FORBIDDEN:
        hits = len(rx.findall(html))
        if hits:
            (errors if level == "ERROR" else warnings).append(
                f"{msg}（命中 {hits} 处）")

    checker = LeafChecker()
    try:
        checker.feed(html)
    except Exception as e:  # 容错：解析失败不致命，只提示
        warnings.append(f"HTML 解析中断: {e}")

    if checker.gradient_backgrounds:
        sample = "；".join(f"第 {line} 行 {col} 列 <{tag}>"
                           for line, col, tag in checker.gradient_backgrounds[:5])
        warnings.append(
            f"[darkmode-no-gradient] {len(checker.gradient_backgrounds)} 处渐变背景，"
            f"可能触发公众号内容结构检测；文字/卡片背景建议改为主题内纯色或 rgba 纯色，"
            f"装饰渐变也需人工确认。位置：{sample}")

    if checker.small_line_heights:
        sample = "；".join(
            f"第 {line} 行 {col} 列 <{tag}> line-height:{value}"
            for line, col, tag, value in checker.small_line_heights[:5])
        warnings.append(
            f"[line-height-too-small] {len(checker.small_line_heights)} 处行高过小，"
            f"公众号预检可能提示「行高异常」，多行文本也可能重叠；"
            f"上标等行内元素应继承段落行高，不要用 line-height:0。位置：{sample}")

    has_cjk = bool(CJK.search(html))
    if has_cjk and checker.span_leaf_count == 0:
        errors.append("全文没有任何 <span leaf=\"\"> 包裹——"
                      "粘贴到公众号后样式会大面积丢失")
    elif checker.unwrapped:
        sample = "；".join(f"「{s}」(在 <{p}> 内)"
                           for s, p in checker.unwrapped[:5])
        warnings.append(
            f"{len(checker.unwrapped)} 处中文文本未被 <span leaf> 包裹，"
            f"样式可能丢失。例：{sample}")

    if checker.half_punct:
        sample = "；".join(f"「{s}」" for s in checker.half_punct[:5])
        warnings.append(
            f"{len(checker.half_punct)} 处正文疑似半角标点/英文引号，应改中文全角"
            f"（代码块内不计）。例：{sample}")

    return errors, warnings, checker.span_leaf_count


def check_preview(html, name):
    """校验预览页里内嵌的每一套正文片段（跳过预览外壳的 style/script）。"""
    fragments = PREVIEW_FRAGMENT.findall(html)
    if not fragments:
        print(f"✗ {name} 里没有找到 <script type=\"text/plain\" id=\"frag-…\"> 正文片段")
        return 1
    print(f"📋 预览页内嵌片段校验: {name}")
    failed = 0
    for key, body in fragments:
        errors, warnings, leaf_n = validate(body, key)
        print(f"\n── {key} · span leaf {leaf_n} 处")
        if errors:
            failed += 1
            for e in errors:
                print(f"   ❌ {e}")
        if warnings:
            for w in warnings:
                print(f"   ⚠️  {w}")
        if not errors and not warnings:
            print("   ✅ 0 ERROR / 0 WARNING")
    if failed:
        print(f"\n❌ {failed} 套片段有 ERROR")
        return 1
    print("\n✅ 全部片段无致命问题")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="HTML 文件路径")
    ap.add_argument("--stdin", action="store_true", help="从标准输入读取")
    ap.add_argument("--preview", action="store_true",
                    help="把文件当作三风格预览页，校验其中内嵌的正文片段")
    args = ap.parse_args()

    if args.stdin or not args.file:
        html = sys.stdin.read()
        name = "<stdin>"
    else:
        with open(args.file, encoding="utf-8", errors="replace") as f:
            html = f.read()
        name = args.file

    if args.preview:
        sys.exit(check_preview(html, name))

    errors, warnings, leaf_n = validate(html, name)

    print(f"📋 公众号 HTML 合规校验: {name}")
    print(f"   span leaf 包裹: {leaf_n} 处")
    if errors:
        print(f"\n❌ ERROR ×{len(errors)}（必须修复，否则粘贴后失效）:")
        for e in errors:
            print(f"   • {e}")
    if warnings:
        print(f"\n⚠️  WARNING ×{len(warnings)}（建议检查）:")
        for w in warnings:
            print(f"   • {w}")
    if not errors and not warnings:
        print("\n✅ 完全合规，可直接粘贴到公众号编辑器")
    elif not errors:
        print("\n✅ 无致命问题，可粘贴（warning 请人工确认）")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
