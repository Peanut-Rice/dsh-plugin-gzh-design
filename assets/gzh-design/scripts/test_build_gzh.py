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
