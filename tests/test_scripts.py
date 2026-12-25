"""skills/research-report/scripts/check_report.py の動作を確かめるテスト。

HTMLへの変換（render.mjs）のテストは md-renderer（https://github.com/knk1313/md-renderer）にある。

調査の題材は架空のもの（tests/fixtures/）を使う。
実行：python3 -m unittest discover -s tests
"""
from __future__ import annotations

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

    def test_quote_checks_matching_closer_and_every_quote_in_line(self):
        with tempfile.TemporaryDirectory() as d:
            sources = Path(d) / "sources"
            sources.mkdir()
            (sources / "1.txt").write_text("市は別のことを言った", encoding="utf-8")
            md = "# 題\n\n## 結論\n\n- a〔1〕原文：「市は\"重点\"を置く」と原文：「全く無い文」\n\n## 出典\n\n1. [x](https://example.com/)\n"
            r = self.check_text(md, "--texts", str(sources))
        self.assertEqual(r.returncode, 1)
        self.assertIn("見つからない：市は\"重点\"を置く", r.stdout)
        self.assertIn("見つからない：全く無い文", r.stdout)

    BODY = "# 題\n\n{lead}\n\n## 結論\n\n- a〔1〕\n\n{body}\n\n## 分かっていないこと\n\nない\n\n## 出典\n\n1. [x](https://example.com/)\n"

    def check_quote(self, quote: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "1.txt").write_text("市は「重点」を置くと述べた。運転手は足りない。", encoding="utf-8")
            return self.check_text(self.BODY.format(lead="", body=quote), "--texts", d)

    def test_every_written_quote_is_checked(self):
        # 照合していない引用を、件数にも入れずに成功で終わらせない
        for quote in ('> 原文："運転手は\n> 余っている"', "> 原文：「市は「重点」を置かない」", "> 原文：『運転手は余っている』"):
            with self.subTest(quote):
                r = self.check_quote(quote)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("原文の引用 1件（不一致 1件）", r.stdout)
        for quote in ('> 原文："運転手は\n> 足りない"\n>\n> 続きの段落', "> 原文：「市は「重点」を置く」と述べた", "> 原文：『運転手は足りない』"):
            with self.subTest(quote):
                r = self.check_quote(quote)
                self.assertEqual(r.returncode, 0, r.stdout)
                self.assertIn("原文の引用 1件（不一致 0件）", r.stdout)

    def test_quote_without_marks_is_an_error(self):
        for quote in ("> 原文：運転手は足りない", '> 原文："運転手は足りない'):
            with self.subTest(quote):
                r = self.check_quote(quote)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("照合できない", r.stdout)
        self.assertIn("原文の引用 0件", self.check_quote("訳語に原語を添えた（原文：coverage）。").stdout)

    def test_quote_marks_inside_a_quote_do_not_end_it(self):
        # 引用の中の "…" で切ると、残りを照合しないまま「一致」になる
        source = '市は"重点"を置くと述べた。We call this "attention" (or "focus") and report good results.'
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "1.txt").write_text(source, encoding="utf-8")
            for quote in (
                '> 原文："市は"重点"を置かないと述べた"',
                '> 原文："市は"重点"を置かない"と述べた〔1〕',
                '> 原文：""重点"を置かない"',
                '> 原文："We call this "attention" and nothing else matters"',
                '> 原文："We call this "attention" (or "focus") and\n> nothing else matters" と述べた',
                '> **原文**："どこにもない文"',
            ):
                with self.subTest(quote):
                    r = self.check_text(self.BODY.format(lead="", body=quote), "--texts", d)
                    self.assertEqual(r.returncode, 1, r.stdout)
                    self.assertIn("原文の引用 1件（不一致 1件）", r.stdout)
            for quote in (
                '> 原文："市は"重点"を置くと述べた"',
                '> 原文：""重点"を置くと述べた"〔1〕',
                '> 原文："We call this "attention" (or "focus") and\n> report good results." と述べた',
                '> 原文："市は"と始まる。',
                '> 原文："市は"（訳："shi wa"）',
                '> **原文**："市は"',
            ):
                with self.subTest(quote):
                    r = self.check_text(self.BODY.format(lead="", body=quote), "--texts", d)
                    self.assertEqual(r.returncode, 0, r.stdout)
                    self.assertIn("原文の引用 1件（不一致 0件）", r.stdout)

    def test_source_number_in_lead_is_checked(self):
        r = self.check_text(self.BODY.format(lead="リード文〔9〕。", body=""))
        self.assertEqual(r.returncode, 1)
        self.assertIn("〔9〕が、出典の一覧にない", r.stdout)

    def test_source_number_that_html_cannot_link_is_an_error(self):
        for cite in ("〔1〜3〕", "〔1-3〕", "〔１〕", "〔1・2〕"):
            with self.subTest(cite):
                r = self.check_text(self.BODY.format(lead="", body=f"b{cite}"))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn(f"{cite}は、出典の番号として読まれない", r.stdout)
        # 根拠の場所は、出典の番号ではない
        r = self.check_text(self.BODY.format(lead="", body="b〔p.5 §3.2〕と〔2024年〕と〔3章〕"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_hash_line_in_code_block_is_not_a_heading(self):
        r = self.check_text(self.BODY.format(lead="", body="```bash\n# 依存を入れる\nnpm ci\n```"))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_length_warning(self):
        r = self.check_text("# 題\n\n## 結論\n\n- a〔1〕\n\n## 分かっていないこと\n\nない\n\n## 出典\n\n1. [x](https://example.com/)\n", "--max-chars", "1")
        self.assertEqual(r.returncode, 0)
        self.assertIn("注意：本文が", r.stdout)

    def test_bad_arguments(self):
        r = run("check_report.py", "no-such-file.md")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
