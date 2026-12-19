#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_gzh.py 的回归测试。

跑法（在 scripts 目录或仓库根目录都行）：
    python -m unittest test_build_gzh -v
    python test_build_gzh.py
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_gzh as b  # noqa: E402
import gzh_themes as th  # noqa: E402

FIXTURE = HERE / "fixtures" / "all-components.md"
CLI = HERE / "build_gzh.py"
VALIDATOR = HERE / "validate_gzh_html.py"


class PunctuationTests(unittest.TestCase):
    def test_half_width_to_full_width(self):
        self.assertEqual(b.normalize_punct("中文,中文"), "中文，中文")
        self.assertEqual(b.normalize_punct("中文;中文"), "中文；中文")
        self.assertEqual(b.normalize_punct("中文!中文"), "中文！中文")
        self.assertEqual(b.normalize_punct("中文?中文"), "中文？中文")
        self.assertEqual(b.normalize_punct("中文:中文"), "中文：中文")

    def test_decimal_and_url_untouched(self):
        self.assertEqual(b.normalize_punct("3.5 倍"), "3.5 倍")
        self.assertEqual(b.normalize_punct("https://a.com/x?y=1&z=2"),
                         "https://a.com/x?y=1&z=2")

    def test_quotes_parens_ellipsis(self):
        self.assertEqual(b.normalize_punct('他说"好"'), "他说“好”")
        self.assertEqual(b.normalize_punct("中文(英文)"), "中文（英文）")
        self.assertEqual(b.normalize_punct("等等..."), "等等……")
        self.assertEqual(b.normalize_punct("这是 don't 测试"), "这是 don’t 测试")


class ParseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = b.parse_markdown(FIXTURE.read_text(encoding="utf-8"))

    def kinds(self):
        return [x.kind for x in self.blocks]

    def test_title_and_headings(self):
        heading = self.blocks[0]
        self.assertEqual((heading.kind, heading.level), ("heading", 1))
        self.assertEqual(b.article_title(self.blocks), "组件全覆盖测试稿")
        self.assertIn("heading", self.kinds())

    def test_all_block_types(self):
        kinds = set(self.kinds())
        for kind in ("para", "quote", "list", "table", "code", "image", "hr"):
            self.assertIn(kind, kinds)

    def test_table_alignment(self):
        table = next(x for x in self.blocks if x.kind == "table")
        self.assertEqual(table.header, ["名称", "说明", "数量"])
        self.assertEqual(table.aligns, ["left", "center", "right"])
        self.assertEqual(len(table.rows), 3)

    def test_code_keeps_indent_and_blank_line(self):
        code = next(x for x in self.blocks if x.kind == "code")
        self.assertIn("    # 保留缩进", code.lines)
        self.assertIn("", code.lines)
        self.assertEqual(code.lines[-1], 'print(hello("排版"))')

    def test_list_levels_and_numbers(self):
        items = []
        for block in self.blocks:
            if block.kind == "list":
                items.extend(block.items)
        self.assertEqual(len(items), 7)
        self.assertIn("1.", [i.marker for i in items])
        self.assertTrue(any(i.level == 1 for i in items))

    def test_image(self):
        image = next(x for x in self.blocks if x.kind == "image")
        self.assertEqual(image.src, "https://example.com/demo.png")

    def test_html_img_inside_code_fence_is_kept(self):
        raw = '# 标题\n\n```html\n<img src="x.png">\n```\n\n正文。\n'
        blocks = b.parse_markdown(raw)
        self.assertEqual([x.kind for x in blocks], ["heading", "code", "para"])
        self.assertIn('<img src="x.png">', blocks[1].lines[0])

    def test_html_img_inside_inline_code_is_not_an_image(self):
        raw = '# 标题\n\n示例 `<img src="x.png">` 结束。\n'
        blocks = b.parse_markdown(raw)
        self.assertEqual([x.kind for x in blocks], ["heading", "para"])
        fragment = b.render_blocks(blocks, th.get("graphite"), False)
        self.assertIn("&lt;img src=", fragment)
        self.assertNotIn("<img src=", fragment)


class FragmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = FIXTURE.read_text(encoding="utf-8")
        cls.blocks = b.parse_markdown(raw)
        cls.fragments = {
            t.key: b.render_blocks(cls.blocks, t, False) for t in th.THEMES.values()
        }

    def test_fidelity_100_percent(self):
        expected = b.expected_text(self.blocks, False)
        for key, fragment in self.fragments.items():
            ratio, detail = b.fidelity_report(expected, b.actual_text(fragment))
            self.assertEqual(ratio, 1.0, f"{key} 文字不一致：{detail}")

    def test_platform_validation_clean(self):
        for key, fragment in self.fragments.items():
            errors, warnings, _ = b.validate_fragment(fragment)
            self.assertEqual(errors, [], key)
            self.assertEqual(warnings, [], key)

    def test_required_structures(self):
        for key, fragment in self.fragments.items():
            self.assertIn("<table", fragment, key)
            self.assertIn("<img src=", fragment, key)
            self.assertIn("&nbsp;", fragment, key)
            self.assertIn('leaf=""', fragment, key)
            self.assertNotIn("<div", fragment.lower(), key)
            self.assertNotIn("<style", fragment.lower(), key)
            self.assertNotIn("position:", fragment.lower(), key)

    def test_with_title(self):
        expected = b.expected_text(self.blocks, True)
        for t in th.THEMES.values():
            fragment = b.render_blocks(self.blocks, t, True)
            ratio, _ = b.fidelity_report(expected, b.actual_text(fragment))
            self.assertEqual(ratio, 1.0)
            self.assertIn("组件全覆盖测试稿", b.actual_text(fragment))

    def test_reference_note_style(self):
        blocks = b.parse_markdown("# 标题\n\n正文。\n\n参考资料：Peter Walker, OpenRouter\n")
        fragment = b.render_blocks(blocks, th.get("graphite"), False)
        self.assertIn("font-size:13px", fragment)
        self.assertIn("参考资料：Peter Walker, OpenRouter", b.actual_text(fragment))


REFERENCE_SAMPLE = (
    "# 标题\n\n"
    "一项研究给出结论。\\[1\\]\n\n"
    "另一项研究给出结论。[2] 以及综述。\\[1, 3\\]\n\n"
    "### 参考文献\n\n"
    "\\[1\\] OpenRouter. **State of AI 2026**. 2026.\n"
    "https://openrouter.ai/state-of-ai/2026\n\n"
    "\\[2\\] LangChain. **2027 State of Agent Engineering**. 2026.\n"
    "https://www.langchain.com/state-of-agent-engineering\n"
)


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = b.parse_markdown(REFERENCE_SAMPLE)
        cls.references = next(x for x in cls.blocks if x.kind == "references")

    def test_reference_section_is_parsed_as_one_block(self):
        refs = [x for x in self.blocks if x.kind == "references"]
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0].text, "参考文献")
        self.assertEqual([i.marker for i in refs[0].items], ["[1]", "[2]"])
        self.assertTrue(refs[0].items[0].text.startswith("OpenRouter."))
        self.assertNotIn("\\[", refs[0].items[0].text)
        self.assertTrue(refs[0].items[0].text.endswith(
            "https://openrouter.ai/state-of-ai/2026"))

    def test_reference_rendering_all_themes(self):
        expected = b.expected_text(self.blocks, False)
        for key, theme in th.THEMES.items():
            fragment = b.render_blocks(self.blocks, theme, False)
            visible = b.actual_text(fragment)
            ratio, detail = b.fidelity_report(expected, visible)
            self.assertEqual(ratio, 1.0, f"{key} 文字不一致：{detail}")
            self.assertEqual(b.validate_fragment(fragment)[:2], ([], []), key)
            # 转义的引用编号不再把反斜杠漏进正文；URL 独占一行。
            self.assertNotIn("\\[", visible, key)
            self.assertNotIn("2026.https://", fragment, key)
            self.assertIn("</span><br><span", fragment, key)
            self.assertEqual(fragment.count("vertical-align:super"), 3, key)
            self.assertIn('text-indent:-2.2em', fragment, key)
            self.assertIn("word-break:break-word", fragment, key)
            self.assertIn("overflow-wrap:anywhere", fragment, key)
            self.assertIn("OpenRouter", visible)
            self.assertIn("https://openrouter.ai/state-of-ai/2026", visible)

    def test_inline_citations_plain_and_escaped(self):
        theme = th.get("graphite")
        for source, marker in (("结论。\\[1\\]", "[1]"),
                               ("结论。[2]", "[2]"),
                               ("结论。\\[1, 3\\]", "[1, 3]")):
            fragment = b.render_inline(source, theme)
            self.assertIn("vertical-align:super", fragment)
            self.assertIn("&#8288;", fragment)
            self.assertIn(marker, b.actual_text(fragment))
            self.assertNotIn("\\", b.actual_text(fragment))

    def test_inline_citations_inherit_line_height(self):
        """上标不能压成 line-height:0，否则公众号预检会报「行高异常」。"""
        for key, theme in th.THEMES.items():
            fragment = b.render_inline("结论。\\[1\\]", theme)
            citation = re.search(
                r'<span style="[^"]*vertical-align:super[^"]*">', fragment)
            self.assertIsNotNone(citation, key)
            self.assertNotIn("line-height", citation.group(0), key)
            errors, warnings, _ = b.validate_fragment(fragment)
            self.assertEqual((errors, warnings), ([], []), key)

    def test_numeric_brackets_in_markdown_link_stay_a_link(self):
        fragment = b.render_inline("[1](https://example.com)", th.get("graphite"))
        self.assertNotIn("vertical-align:super", fragment)
        self.assertIn("1", b.actual_text(fragment))

    def test_ordered_reference_list_and_section_boundary(self):
        raw = ("# 标题\n\n正文[1]。\n\n## References\n\n"
               "1. First report. https://a.example/x\n"
               "2. Second report. https://b.example/y\n\n"
               "## 附录\n\n普通段落。\n")
        blocks = b.parse_markdown(raw)
        self.assertEqual([x.kind for x in blocks],
                         ["heading", "para", "references", "heading", "para"])
        refs = blocks[2]
        self.assertEqual([i.marker for i in refs.items], ["1.", "2."])
        self.assertEqual([i.text for i in refs.items], [
            "First report. https://a.example/x",
            "Second report. https://b.example/y",
        ])
        for theme in th.THEMES.values():
            fragment = b.render_blocks(blocks, theme, False)
            ratio, detail = b.fidelity_report(
                b.expected_text(blocks, False), b.actual_text(fragment))
            self.assertEqual(ratio, 1.0, detail)
            self.assertEqual(b.validate_fragment(fragment)[:2], ([], []))

    def test_bracket_entries_without_blank_lines_are_split(self):
        raw = ("# 标题\n\n## 参考文献\n\n"
               "[1] A. 2026. [2] B. 2027.\n")
        refs = next(x for x in b.parse_markdown(raw) if x.kind == "references")
        self.assertEqual([i.marker for i in refs.items], ["[1]", "[2]"])
        self.assertEqual(refs.items[0].text, "A. 2026.")
        self.assertEqual(refs.items[1].text, "B. 2027.")

    def test_markdown_link_in_reference_keeps_title_and_url(self):
        raw = ("# 标题\n\n正文[1]。\n\n## 参考文献\n\n"
               "[1] 作者. [报告标题](https://example.com/report)。\n")
        blocks = b.parse_markdown(raw)
        for theme in th.THEMES.values():
            fragment = b.render_blocks(blocks, theme, False)
            visible = b.actual_text(fragment)
            self.assertIn("报告标题", visible)
            self.assertIn("https://example.com/report", visible)
            self.assertEqual(fragment.count("vertical-align:super"), 1)
            ratio, detail = b.fidelity_report(
                b.expected_text(blocks, False), visible)
            self.assertEqual(ratio, 1.0, detail)
            self.assertEqual(b.validate_fragment(fragment)[:2], ([], []))


class PreviewTests(unittest.TestCase):
    def run_cli(self, *extra, out=None):
        out = out or tempfile.mkdtemp(prefix="gzh-test-")
        result = subprocess.run(
            [sys.executable, str(CLI), str(FIXTURE), "-o", out, *extra],
            text=True, encoding="utf-8", capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return out, result

    def test_single_preview_file_with_three_styles(self):
        out, result = self.run_cli("--fragments")
        path = Path(out) / "all-components_三风格预览.html"
        self.assertTrue(path.is_file())
        page = path.read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'<script type="text/plain" id="frag-', page)), 3)
        self.assertEqual(len(re.findall(r'data-panel="(?:graphite|vermilion|celadon)"', page)), 3)
        self.assertIn("全部对照", page)
        self.assertIn("677px", page)
        self.assertNotIn("<br class=\"title-break\">", page.split("<title>")[1].split("</title>")[0])
        self.assertTrue((Path(out) / "fragments" / "graphite.html").is_file())
        self.assertIn("文字保真 100.00%", result.stdout)

    def test_preview_validator(self):
        out, _ = self.run_cli()
        path = Path(out) / "all-components_三风格预览.html"
        result = subprocess.run(
            [sys.executable, str(VALIDATOR), "--preview", str(path)],
            text=True, encoding="utf-8", capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("graphite", result.stdout)

    def test_idempotent(self):
        one, _ = self.run_cli()
        two, _ = self.run_cli()
        name = "all-components_三风格预览.html"
        a = (Path(one) / name).read_bytes()
        c = (Path(two) / name).read_bytes()
        self.assertEqual(a, c)

    def test_subset_and_with_title(self):
        out, _ = self.run_cli("--styles", "celadon", "--with-title")
        pages = list(Path(out).glob("*预览.html"))
        self.assertEqual(len(pages), 1)
        page = pages[0].read_text(encoding="utf-8")
        self.assertEqual(page.count('<article class="panel" data-panel="'), 1)
        self.assertNotIn('data-target="all"', page)
        self.assertIn("组件全覆盖测试稿", page)

    def test_long_title_break_only_in_masthead(self):
        title = "做了些爆款 Skills 以后，我对 Skills 的看法"
        self.assertIn('<br class="title-break">', b.title_html(title))
        self.assertNotIn("<br", b.title_html("短标题"))

    def test_local_image_is_copied_for_preview(self):
        import base64
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2nXQAAAAASUVORK5CYII=")
        src_dir = tempfile.mkdtemp(prefix="gzh-src-")
        os.makedirs(os.path.join(src_dir, "pics"))
        with open(os.path.join(src_dir, "pics", "one.png"), "wb") as f:
            f.write(png)
        article = os.path.join(src_dir, "图.md")
        Path(article).write_text("# 图片测试\n\n正文。\n\n![本地](pics/one.png)\n",
                                 encoding="utf-8")
        out = tempfile.mkdtemp(prefix="gzh-out-")
        result = subprocess.run(
            [sys.executable, str(CLI), article, "-o", out],
            text=True, encoding="utf-8", capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((Path(out) / "assets" / "01-one.png").is_file())
        page = next(Path(out).glob("*预览.html")).read_text(encoding="utf-8")
        self.assertIn('src="assets/01-one.png"', page)
        self.assertIn("重新上传", page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
