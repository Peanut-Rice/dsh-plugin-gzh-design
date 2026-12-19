#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三种公众号排版风格的组件渲染器 —— 风格的单一定义来源。

本文件只产出「可直接粘贴进公众号编辑器」的内联样式 HTML 片段：
样式全部内联、不用 class / id / div / style 标签、不用 flex / grid / 媒体查询、
不用渐变 / 阴影 / 外部字体，每个文字节点都包在 <span leaf=""> 里。

改设计时只改这里（以及 references/theme-*.md 的说明），再跑：
    python scripts/build_gzh.py 文章.md
    python scripts/component_lint.py .
"""

from __future__ import annotations

SANS = ("-apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB',"
        "'Microsoft YaHei','Source Han Sans SC','Noto Sans CJK SC',sans-serif")
SERIF = ("Georgia,'Songti SC','Source Han Serif SC','Noto Serif CJK SC',"
         "SimSun,'STSong',serif")
MONO = "'SF Mono',SFMono-Regular,Consolas,Monaco,'Courier New',monospace"


def leaf(text: str) -> str:
    """公众号里唯一可靠的文字包裹方式。"""
    return f'<span leaf="">{text}</span>'


def _rule(height: int, color: str, width: str = "100%") -> str:
    """纯装饰细线；内部必须有 <span leaf><br></span>。"""
    return (f'<section style="width:{width};height:{height}px;background:{color};'
            f'margin:0 auto;"><span leaf=""><br></span></section>')


class Theme:
    """一套风格的全部设计变量与组件。子类只覆盖有差异的组件。"""

    key = ""
    name = ""
    tagline = ""
    use_cases: tuple[str, ...] = ()
    design_note = ""

    # 字体
    body_font = SANS
    heading_font = SANS
    # 字号 / 节奏
    body_size = "16px"
    body_line = "1.85"
    body_track = "0.01em"
    para_gap = "22px"
    padding = "0 12px"
    list_gap = "10px"
    code_rule = "3px"
    # 颜色
    ink = "#1B1A18"
    text = "#2C2A27"
    muted = "#6E6962"
    accent = "#1B1A18"
    accent_deep = "#1B1A18"
    hairline = "#D9D4CB"
    tint = "#F5F3EE"
    code_bg = "#F4F2ED"
    code_text = "#33302B"
    inline_code_text = "#4A3A2C"
    quote_text = "#4B4740"
    table_head_bg = "transparent"
    table_head_text = "#1B1A18"
    strong_color = "#1B1A18"
    # 纸色（写进粘贴内容，深色模式下仍保持浅色纸面）
    paper = "#FFFFFF"
    # 参考文献 / 文中引用
    ref_font = SANS
    ref_size = "14px"
    ref_line = "1.85"
    ref_track = "0.01em"
    ref_text = "#4B4740"
    ref_gap = "14px"
    ref_top = "56px"
    ref_marker = "#5C4A38"
    ref_url = "#5C4A38"
    ref_heading_color = "#6E6962"

    # ── 行内 ────────────────────────────────────────────────
    def strong(self, inner: str) -> str:
        return (f'<strong style="font-weight:700;color:{self.strong_color};">'
                f'{inner}</strong>')

    def em(self, inner: str) -> str:
        # 中文没有真正的斜体；映射成加粗，避免浏览器伪斜体糊字。
        return self.strong(inner)

    def mark(self, inner: str) -> str:
        return (f'<strong style="font-weight:700;color:{self.accent_deep};">'
                f'{inner}</strong>')

    def strike(self, inner: str) -> str:
        return (f'<span style="text-decoration:line-through;color:{self.muted};">'
                f'{inner}</span>')

    def inline_code(self, text: str) -> str:
        return (f'<span style="font-family:{MONO};font-size:0.92em;'
                f'background:{self.code_bg};color:{self.inline_code_text};'
                f'padding:1px 5px;border-radius:3px;">{leaf(text)}</span>')

    # ── 块 ──────────────────────────────────────────────────
    def container(self, inner: str) -> str:
        # 上下各留 1px：防止子元素 margin 塌陷到纸面之外，纸色才能完整包住正文。
        hpad = self.padding.split()[-1]
        return (
            f'<section style="font-family:{self.body_font};font-size:{self.body_size};'
            f'line-height:{self.body_line};letter-spacing:{self.body_track};'
            f'color:{self.text};text-align:justify;word-break:break-word;'
            f'background:{self.paper};padding:1px {hpad};">\n{inner}\n</section>'
        )

    def title(self, inner: str) -> str:
        return (
            f'<h1 style="margin:8px 0 30px;font-family:{self.heading_font};'
            f'font-size:26px;line-height:1.45;font-weight:700;'
            f'letter-spacing:0.02em;color:{self.ink};text-align:left;">'
            f'{inner}</h1>'
        )

    def paragraph(self, inner: str) -> str:
        return (
            f'<p style="margin:0 0 {self.para_gap};font-size:{self.body_size};'
            f'line-height:{self.body_line};letter-spacing:{self.body_track};'
            f'color:{self.text};text-align:justify;">{inner}</p>'
        )

    def h2(self, inner: str) -> str:  # 章节标题
        raise NotImplementedError

    def h3(self, inner: str) -> str:  # 小节标题
        raise NotImplementedError

    def quote(self, paras: list[str]) -> str:
        raise NotImplementedError

    def divider(self) -> str:
        raise NotImplementedError

    def note(self, inner: str) -> str:
        """参考资料 / 数据来源这类短注脚：更小、更灰、上方一条细线。"""
        return (
            f'<section style="margin:40px 0 0;padding-top:16px;'
            f'border-top:1px solid {self.hairline};">'
            f'<p style="margin:0;font-family:{self.body_font};font-size:13px;'
            f'line-height:1.8;letter-spacing:0.01em;color:{self.muted};'
            f'text-align:left;">{inner}</p></section>'
        )

    def cite(self, inner: str) -> str:
        """文中引用编号：小号上标 + 强调深色，编号文字保持原样。

        不写 line-height:0：公众号预检会把过小的行高提示为「行高异常」。
        上标继承段落的数值行高，随 0.72em 字号等比缩小。
        """
        return (
            f'<span style="font-size:0.72em;'
            f'color:{self.accent_deep};font-weight:700;vertical-align:super;'
            f'letter-spacing:0.02em;white-space:nowrap;">'
            # 词连接符：让引用编号紧跟上一句，句末不会孤零零掉到下一行。
            f'{leaf("&#8288;" + inner)}</span>'
        )

    def reference_url(self, text: str) -> str:
        """参考文献里的裸 URL：可断行、不退化成按钮样式，也不伪造超链接。"""
        return (
            f'<span style="font-family:{self.ref_font};font-size:0.93em;'
            f'letter-spacing:0;color:{self.ref_url};word-break:break-word;'
            f'overflow-wrap:anywhere;">{leaf(text)}</span>'
        )

    @staticmethod
    def _reference_width(items: list[tuple[str, str]]) -> str:
        longest = max((len(marker) for marker, _ in items if marker), default=1)
        width = max(2.2, longest * 0.55 + 0.55)
        return f"{width:.2f}".rstrip("0").rstrip(".")

    def reference_heading(self, inner: str) -> str:
        return (
            f'<h4 style="margin:0 0 16px;font-family:{self.heading_font};'
            f'font-size:13px;line-height:1.6;font-weight:700;'
            f'letter-spacing:0.18em;color:{self.ref_heading_color};'
            f'text-align:left;">{inner}</h4>'
        )

    def references(self, heading: str,
                   items: list[tuple[str, str]]) -> str:
        """参考文献章节：通栏细线开场，编号对齐，条目悬挂缩进。"""
        width = self._reference_width(items)
        rows: list[str] = []
        last = len(items) - 1
        for k, (marker, body) in enumerate(items):
            bottom = "0" if k == last else self.ref_gap
            base = (
                f'margin:0 0 {bottom};font-family:{self.ref_font};'
                f'font-size:{self.ref_size};line-height:{self.ref_line};'
                f'letter-spacing:{self.ref_track};color:{self.ref_text};'
                f'text-align:left;'
            )
            if marker:
                rows.append(
                    f'<section style="{base}padding-left:{width}em;'
                    f'text-indent:-{width}em;">'
                    f'<span style="display:inline-block;width:{width}em;'
                    f'text-indent:0;vertical-align:top;color:{self.ref_marker};'
                    f'font-weight:700;">{leaf(marker)}</span>{body}</section>'
                )
            else:
                rows.append(f'<section style="{base}">{body}</section>')
        return (
            f'<section style="margin:{self.ref_top} 0 0;padding-top:18px;'
            f'border-top:1px solid {self.hairline};">'
            f'{self.reference_heading(heading)}\n'
            + "\n".join(rows) + "\n</section>"
        )

    def list_item(self, marker: str, inner: str, level: int = 0) -> str:
        indent = 18 + 18 * level
        return (
            f'<section style="margin:0 0 {self.list_gap};padding-left:{indent}px;'
            f'text-indent:-{indent}px;font-size:{self.body_size};'
            f'line-height:{self.body_line};letter-spacing:{self.body_track};'
            f'color:{self.text};text-align:justify;">'
            f'<span style="display:inline-block;width:{indent}px;color:{self.accent};'
            f'font-weight:700;">{leaf(marker)}</span>{inner}</section>'
        )

    def table(self, header: list[str], rows: list[list[str]],
              aligns: list[str]) -> str:
        cells = [header] + rows
        out = [
            '<section style="margin:8px 0 26px;">',
            f'<table style="width:100%;border-collapse:collapse;'
            f'font-family:{self.body_font};font-size:14px;line-height:1.7;'
            f'color:{self.text};">',
        ]
        for r, row in enumerate(cells):
            tag = "th" if r == 0 else "td"
            out.append("<tr>")
            for c, cell in enumerate(row):
                left = "0" if c == 0 else "10px"
                right = "0" if c == len(row) - 1 else "10px"
                vertical = "11px" if r == 0 else "10px"
                pad = f"{vertical} {right} {vertical} {left}"
                align = aligns[c] if c < len(aligns) else "left"
                if r == 0:
                    extra = (f'border-bottom:1.5px solid {self.accent};'
                             f'font-weight:700;color:{self.table_head_text};'
                             f'background:{self.table_head_bg};')
                else:
                    extra = f'border-bottom:1px solid {self.hairline};'
                out.append(
                    f'<{tag} style="padding:{pad};text-align:{align};'
                    f'vertical-align:top;{extra}">{cell}</{tag}>')
            out.append("</tr>")
        out.append("</table>")
        out.append("</section>")
        return "".join(out)

    def code(self, lines: list[str]) -> str:
        head = (
            f'<section style="margin:8px 0 26px;padding:16px 18px;'
            f'background:{self.code_bg};border-left:{self.code_rule} solid {self.accent};'
            f'border-radius:0 4px 4px 0;">'
        )
        out = [head]
        for line in lines:
            if line == "":
                out.append(
                    f'<p style="margin:0;font-size:13px;line-height:1.75;">'
                    f'<span leaf=""><br></span></p>')
            else:
                out.append(
                    f'<p style="margin:0;font-family:{MONO};font-size:13px;'
                    f'line-height:1.75;color:{self.code_text};text-align:left;">'
                    f'{leaf(line)}</p>')
        out.append("</section>")
        return "".join(out)

    def image(self, src: str, alt: str = "") -> str:
        alt_attr = f' alt="{alt}"' if alt else ' alt=""'
        return (
            f'<section style="margin:30px 0;text-align:center;">'
            f'<span leaf=""><img src="{src}"{alt_attr} '
            f'style="max-width:100%;height:auto;display:block;margin:0 auto;">'
            f'</span></section>'
        )

    def inline_image(self, src: str, alt: str = "") -> str:
        alt_attr = f' alt="{alt}"' if alt else ' alt=""'
        return (
            f'<span leaf=""><img src="{src}"{alt_attr} '
            f'style="max-width:100%;height:auto;display:block;margin:18px auto;">'
            f'</span>'
        )


class Graphite(Theme):
    """石墨 · 冷静的档案纸。灰阶细线 + 无衬线标题，克制的理性感。"""

    key = "graphite"
    name = "石墨极简"
    tagline = "灰阶、细线、留白：把注意力全部交给内容"
    use_cases = ("科技评论", "产品分析", "专业观点", "方法论")
    design_note = "一条通栏细线开启章节，21px 紧排标题，正文两端对齐。"

    body_font = SANS
    heading_font = SANS
    body_size = "16px"
    body_line = "1.85"
    body_track = "0.01em"
    para_gap = "22px"
    padding = "0 12px"
    ink = "#1B1A18"
    text = "#2C2A27"
    muted = "#6E6962"
    accent = "#1B1A18"
    accent_deep = "#5C4A38"
    hairline = "#D9D4CB"
    tint = "#F5F3EE"
    code_bg = "#F4F2ED"
    code_text = "#33302B"
    inline_code_text = "#5C4A38"
    quote_text = "#4B4740"
    table_head_bg = "transparent"
    table_head_text = "#1B1A18"
    strong_color = "#1B1A18"
    paper = "#FFFFFF"
    ref_font = SANS
    ref_size = "14px"
    ref_line = "1.85"
    ref_track = "0.01em"
    ref_text = "#4B4740"
    ref_gap = "14px"
    ref_top = "56px"
    ref_marker = "#5C4A38"
    ref_url = "#5C4A38"
    ref_heading_color = "#6E6962"

    def h2(self, inner: str) -> str:
        return (
            '<section style="margin:56px 0 26px;">'
            f'<section style="height:1px;background:{self.hairline};'
            'margin:0 0 20px;"><span leaf=""><br></span></section>'
            f'<h3 style="margin:0;font-family:{self.heading_font};font-size:21px;'
            f'line-height:1.55;font-weight:700;letter-spacing:0.04em;'
            f'color:{self.ink};text-align:left;">{inner}</h3>'
            '</section>'
        )

    def h3(self, inner: str) -> str:
        return (
            f'<h4 style="margin:34px 0 12px;font-family:{self.heading_font};'
            f'font-size:17px;line-height:1.6;font-weight:700;letter-spacing:0.03em;'
            f'color:{self.ink};text-align:left;">{inner}</h4>'
        )

    def quote(self, paras: list[str]) -> str:
        body = "".join(
            f'<p style="margin:{"0" if k == len(paras) - 1 else "0 0 10px"};'
            f'font-size:16px;line-height:1.85;letter-spacing:0.01em;'
            f'color:{self.quote_text};text-align:left;">{p}</p>'
            for k, p in enumerate(paras)
        )
        return (
            f'<section style="margin:28px 0 24px;padding:2px 0 2px 18px;'
            f'border-left:2px solid {self.ink};">{body}</section>'
        )

    def divider(self) -> str:
        return (f'<section style="margin:40px 0;height:1px;background:{self.hairline};">'
                '<span leaf=""><br></span></section>')


class Vermilion(Theme):
    """朱砂 · 中文期刊的编辑感。宋体居中标题 + 一道朱红细线。"""

    key = "vermilion"
    name = "朱砂"
    tagline = "白纸、宋体、朱红：给观点文章一层印刷品的重量"
    use_cases = ("观点文章", "深度报道", "品牌叙事", "行业观察")
    design_note = "居中宋体标题，上方一道 26px 朱红短线；正文行高 1.9，引用块暖底。"

    body_font = SANS
    heading_font = SERIF
    body_size = "16.5px"
    body_line = "1.9"
    body_track = "0.02em"
    para_gap = "24px"
    padding = "0 14px"
    ink = "#1A1815"
    text = "#2B2723"
    muted = "#7A7068"
    accent = "#B23A2E"
    accent_deep = "#8C2C23"
    hairline = "#E5DDD3"
    tint = "#FBF4F1"
    code_bg = "#F7F4EF"
    code_text = "#332F2A"
    inline_code_text = "#8C2C23"
    quote_text = "#3B2F2A"
    table_head_bg = "#F8F1ED"
    table_head_text = "#7A2C25"
    strong_color = "#1A1815"
    paper = "#FFFDFB"
    ref_font = SERIF
    ref_size = "14px"
    ref_line = "1.9"
    ref_track = "0.01em"
    ref_text = "#4B423C"
    ref_gap = "15px"
    ref_top = "60px"
    ref_marker = "#B23A2E"
    ref_url = "#8C2C23"
    ref_heading_color = "#8C2C23"

    def title(self, inner: str) -> str:
        return (
            f'<h1 style="margin:10px 0 34px;font-family:{self.heading_font};'
            f'font-size:27px;line-height:1.5;font-weight:700;letter-spacing:0.04em;'
            f'color:{self.ink};text-align:center;">{inner}</h1>'
        )

    def h2(self, inner: str) -> str:
        return (
            '<section style="margin:60px 0 26px;text-align:center;">'
            f'<section style="width:26px;height:2px;background:{self.accent};'
            'margin:0 auto 16px;"><span leaf=""><br></span></section>'
            f'<h3 style="margin:0;font-family:{self.heading_font};font-size:23px;'
            f'line-height:1.5;font-weight:700;letter-spacing:0.06em;'
            f'color:{self.ink};text-align:center;">{inner}</h3>'
            '</section>'
        )

    def h3(self, inner: str) -> str:
        return (
            f'<h4 style="margin:38px 0 14px;padding-left:12px;'
            f'border-left:3px solid {self.accent};font-family:{self.body_font};'
            f'font-size:17.5px;line-height:1.5;font-weight:700;'
            f'letter-spacing:0.02em;color:{self.ink};text-align:left;">{inner}</h4>'
        )

    def reference_heading(self, inner: str) -> str:
        return (
            '<section style="margin:0 0 18px;">'
            f'<section style="width:22px;height:2px;background:{self.accent};'
            'margin:0 0 12px;"><span leaf=""><br></span></section>'
            f'<h4 style="margin:0;font-family:{self.heading_font};font-size:15px;'
            f'line-height:1.6;font-weight:700;letter-spacing:0.2em;'
            f'color:{self.accent_deep};text-align:left;">{inner}</h4>'
            '</section>'
        )

    def quote(self, paras: list[str]) -> str:
        body = "".join(
            f'<p style="margin:{"0" if k == len(paras) - 1 else "0 0 10px"};'
            f'font-size:16px;line-height:1.9;letter-spacing:0.02em;'
            f'color:{self.quote_text};text-align:left;">{p}</p>'
            for k, p in enumerate(paras)
        )
        return (
            f'<section style="margin:28px 0 24px;padding:18px 20px;'
            f'background:{self.tint};border-left:3px solid {self.accent};'
            f'border-radius:0 4px 4px 0;">{body}</section>'
        )

    def image(self, src: str, alt: str = "") -> str:
        alt_attr = f' alt="{alt}"' if alt else ' alt=""'
        return (
            f'<section style="margin:30px 0;padding:6px;background:#FFFFFF;'
            f'border:1px solid {self.hairline};border-radius:4px;text-align:center;">'
            f'<span leaf=""><img src="{src}"{alt_attr} '
            f'style="max-width:100%;height:auto;display:block;margin:0 auto;">'
            f'</span></section>'
        )

    def divider(self) -> str:
        return (f'<section style="margin:40px 0;">'
                f'{_rule(1, self.accent, "36px")}</section>')


class Celadon(Theme):
    """青瓷 · 大留白的文学版式。宋体正文 + 2.0 行高，呼吸感最强。"""

    key = "celadon"
    name = "青瓷"
    tagline = "宋体、2.0 行高、大留白：让长文有呼吸"
    use_cases = ("随笔", "文化评论", "访谈", "个人叙事")
    design_note = "宋体正文 16.5px / 2.0，章节标题下方一道 22px 青灰细线。"

    body_font = SERIF
    heading_font = SERIF
    body_size = "17px"
    body_line = "2.0"
    body_track = "0.02em"
    para_gap = "26px"
    padding = "0 20px"
    list_gap = "12px"
    code_rule = "2px"
    ink = "#2B3630"
    text = "#33332E"
    muted = "#7B827A"
    accent = "#7E9A88"
    accent_deep = "#4C6355"
    hairline = "#DDE4DC"
    tint = "#F3F6F2"
    code_bg = "#F5F7F3"
    code_text = "#3A4038"
    inline_code_text = "#4C6355"
    quote_text = "#46544B"
    table_head_bg = "#EFF4EF"
    table_head_text = "#3F5345"
    strong_color = "#2B3630"
    paper = "#FDFCF7"
    ref_font = SERIF
    ref_size = "14.5px"
    ref_line = "1.9"
    ref_track = "0.01em"
    ref_text = "#46544B"
    ref_gap = "15px"
    ref_top = "64px"
    ref_marker = "#4C6355"
    ref_url = "#4C6355"
    ref_heading_color = "#4C6355"

    def title(self, inner: str) -> str:
        return (
            f'<h1 style="margin:10px 0 36px;font-family:{self.heading_font};'
            f'font-size:28px;line-height:1.55;font-weight:700;letter-spacing:0.04em;'
            f'color:{self.ink};text-align:left;">{inner}</h1>'
        )

    def h2(self, inner: str) -> str:
        return (
            '<section style="margin:66px 0 28px;">'
            f'<h3 style="margin:0;font-family:{self.heading_font};font-size:24px;'
            f'line-height:1.6;font-weight:700;letter-spacing:0.06em;'
            f'color:{self.ink};text-align:left;">{inner}</h3>'
            f'<section style="margin-top:18px;width:22px;height:1px;'
            f'background:{self.accent};"><span leaf=""><br></span></section>'
            '</section>'
        )

    def h3(self, inner: str) -> str:
        return (
            f'<h4 style="margin:38px 0 14px;font-family:{self.heading_font};'
            f'font-size:18px;line-height:1.7;font-weight:700;'
            f'letter-spacing:0.04em;color:{self.ink};text-align:left;">{inner}</h4>'
        )

    def reference_heading(self, inner: str) -> str:
        return (
            '<section style="margin:0 0 18px;">'
            f'<h4 style="margin:0 0 10px;font-family:{self.heading_font};'
            f'font-size:15px;line-height:1.6;font-weight:700;'
            f'letter-spacing:0.18em;color:{self.accent_deep};'
            f'text-align:left;">{inner}</h4>'
            f'<section style="width:22px;height:1px;background:{self.accent};">'
            '<span leaf=""><br></span></section></section>'
        )

    def quote(self, paras: list[str]) -> str:
        body = "".join(
            f'<p style="margin:{"0" if k == len(paras) - 1 else "0 0 12px"};'
            f'font-size:17px;line-height:2.0;letter-spacing:0.03em;'
            f'color:{self.quote_text};text-align:center;">{p}</p>'
            for k, p in enumerate(paras)
        )
        return (
            f'<section style="margin:32px 0;padding:22px 6px;'
            f'border-top:1px solid {self.hairline};'
            f'border-bottom:1px solid {self.hairline};">{body}</section>'
        )

    def divider(self) -> str:
        return (f'<section style="margin:42px 0;">'
                f'{_rule(1, self.accent, "22px")}</section>')


THEMES: dict[str, Theme] = {
    Graphite.key: Graphite(),
    Vermilion.key: Vermilion(),
    Celadon.key: Celadon(),
}

ORDER = (Graphite.key, Vermilion.key, Celadon.key)


def get(key: str) -> Theme:
    try:
        return THEMES[key]
    except KeyError:
        raise SystemExit(
            f"未知风格: {key}（可选: {', '.join(ORDER)}）") from None
