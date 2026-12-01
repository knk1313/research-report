"""skills/research-report/scripts/ の動作を確かめるテスト。

調査の題材は架空のもの（tests/fixtures/）を使う。
実行：python3 -m unittest discover -s tests
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "research-report"
SCRIPTS = SKILL / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True)


def render_text(md: str) -> str:
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "r.md", Path(d) / "r.html"
        src.write_text(md, encoding="utf-8")
        r = run("render.py", str(src), str(out), "--date", "2026-12-02")
        assert r.returncode == 0, r.stderr
        return out.read_text(encoding="utf-8")


def css_selector(cls: str) -> str:
    return "." + re.sub(r"([:\[\].])", r"\\\1", cls)


class RenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = render_text((FIXTURES / "report.md").read_text(encoding="utf-8"))

    def test_no_placeholders_left(self):
        self.assertNotIn("{{", self.html)

    def test_title_lead_and_meta(self):
        self.assertIn("<title>さくら市のコミュニティバスは、利用者を増やせているか</title>", self.html)
        self.assertIn('<h1 class="text-2xl font-semibold leading-normal">', self.html)
        self.assertIn("text-muted-foreground\">架空のさくら市", self.html)
        self.assertIn("作成日：2026-12-02　出典：3件", self.html)

    def test_toc_when_four_or_more_sections(self):
        self.assertIn('aria-label="目次"', self.html)
        short = render_text("# 題\n\n## 結論\n\n- a\n\n## 出典\n\n1. [x](https://example.com/)\n")
        self.assertNotIn('aria-label="目次"', short)

    def test_citations_link_to_sources(self):
        targets = set(re.findall(r'href="#(src-\d+)"', self.html))
        ids = set(re.findall(r'id="(src-\d+)"', self.html))
        self.assertEqual(targets, {"src-1", "src-2", "src-3"})
        self.assertEqual(ids, targets)

    def test_sources_are_external_links_with_site(self):
        self.assertIn('href="https://example.com/sakura/plan.pdf" target="_blank" rel="noopener noreferrer"', self.html)
        self.assertIn('<span class="sr-only">（新しいタブで開く）</span>', self.html)
        self.assertIn("さくら市、2026年3月（2026年12月1日に参照）", self.html)

    def test_numeric_columns_are_right_aligned(self):
        self.assertIn("text-muted-foreground text-right\">利用者</th>", self.html)
        self.assertIn("text-muted-foreground text-left\">年度</th>", self.html)
        self.assertIn("tabular-nums\">120,000人</td>", self.html)

    def test_callouts_become_banners(self):
        self.assertIn('role="status" class="flex items-start gap-2 text-sm leading-relaxed rounded-md p-4 bg-info-surface', self.html)
        self.assertIn("bg-warning-surface", self.html)
        danger = render_text("# 題\n\n> [!CAUTION]\n> 危ない\n")
        self.assertIn('role="alert"', danger)

    def test_quote_is_card_with_badge(self):
        self.assertIn('rounded-lg border bg-card p-4 text-card-foreground"><figure', self.html)
        self.assertIn(">原文</span>", self.html)

    def test_nested_list(self):
        self.assertRegex(self.html, r"<li>西部：.*?<ul class=\"max-w-prose list-disc")

    def test_every_class_is_defined(self):
        css = (SKILL / "assets" / "utilities.css").read_text(encoding="utf-8")
        extra = render_text(
            "# 題\n\n" + "".join(f"> [!{k}]\n> x\n\n" for k in ("NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"))
            + "> 補足：x\n\n> 論文外の補足：x\n\n`code`\n\n```\nblock\n```\n\n---\n\n#### 小\n"
        )
        classes = set()
        for page in (self.html, extra):
            for m in re.finditer(r'class="([^"]+)"', page):
                classes.update(m.group(1).split())
        missing = sorted(c for c in classes if css_selector(c) not in css)
        self.assertEqual(missing, [], "utilities.css に定義のないクラス")

    def test_utilities_css_has_no_color_values(self):
        css = (SKILL / "assets" / "utilities.css").read_text(encoding="utf-8")
        self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b|hsl\(|rgb\(")

    def test_tokens_have_light_and_dark(self):
        self.assertIn("--background:", self.html)
        self.assertIn("@media (prefers-color-scheme: dark)", self.html)
        self.assertIn(':root[data-theme="dark"]', self.html)
        self.assertIn('<body class="bg-background font-sans text-foreground">', self.html)

    def test_html_is_escaped(self):
        page = render_text("# <script>x</script>\n\n本文に<b>タグ</b>と a&b\n")
        self.assertNotIn("<script>x", page)
        self.assertIn("&lt;b&gt;タグ&lt;/b&gt;", page)
        self.assertIn("a&amp;b", page)

    def test_url_with_ampersand_is_not_escaped_twice(self):
        page = render_text("# 題\n\n[x](https://example.com/?a=1&b=2)\n")
        self.assertIn('href="https://example.com/?a=1&amp;b=2"', page)

    def test_location_marker(self):
        page = render_text("# 題\n\n本文〔p.5 §3.2〕\n")
        self.assertIn('<span class="text-sm text-muted-foreground">〔p.5 §3.2〕</span>', page)


class CheckReportTest(unittest.TestCase):
    def test_fixture_passes(self):
        r = run("check_report.py", str(FIXTURES / "report.md"), "--texts", str(FIXTURES / "sources"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("出典 3件", r.stdout)
        self.assertIn("不一致 0件", r.stdout)

    def check_text(self, md: str, *args: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.md"
            p.write_text(md, encoding="utf-8")
            return run("check_report.py", str(p), *args)

    def test_unknown_source_number(self):
        r = self.check_text("# 題\n\n## 結論\n\n- a〔2〕\n\n## 出典\n\n1. [x](https://example.com/)\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("〔2〕が、出典の一覧にない", r.stdout)

    def test_missing_sections_and_comment(self):
        r = self.check_text("# 題\n\n<!-- 案内 -->\n\n## 背景\n\n本文\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("`## 結論` の節がない", r.stdout)
        self.assertIn("`## 出典` の節がない", r.stdout)
        self.assertIn("案内のコメント", r.stdout)

    def test_quote_not_in_sources(self):
        md = (FIXTURES / "report.md").read_text(encoding="utf-8").replace("増便の要望", "存在しない要望")
        r = self.check_text(md, "--texts", str(FIXTURES / "sources"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("原文の引用が、出典の本文に見つからない", r.stdout)

    def test_length_warning(self):
        r = self.check_text("# 題\n\n## 結論\n\n- a〔1〕\n\n## 分かっていないこと\n\nない\n\n## 出典\n\n1. [x](https://example.com/)\n", "--max-chars", "1")
        self.assertEqual(r.returncode, 0)
        self.assertIn("注意：本文が", r.stdout)

    def test_bad_arguments(self):
        r = run("check_report.py", "no-such-file.md")
        self.assertEqual(r.returncode, 2)


class SyncPlainUiTest(unittest.TestCase):
    def test_extracts_three_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "tokens.css"
            r = run("sync_plain_ui.py", str(FIXTURES / "plain-ui"), "--commit", "abc1234", "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            css = out.read_text(encoding="utf-8")
        self.assertIn("コミット abc1234", css)
        self.assertEqual(css.count("--background:"), 3)
        self.assertIn('@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"])', css)
        self.assertIn(':root[data-theme="dark"] {', css)
        for tw in ("@import", "@source", "@theme", "data-accent"):
            self.assertNotIn(tw, css)

    def test_shipped_tokens_are_generated(self):
        css = (SKILL / "assets" / "tokens.css").read_text(encoding="utf-8")
        self.assertIn("scripts/sync_plain_ui.py が作る", css)
        self.assertNotIn("@theme", css)


if __name__ == "__main__":
    unittest.main()
