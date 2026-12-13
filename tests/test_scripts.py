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

    def test_length_warning(self):
        r = self.check_text("# 題\n\n## 結論\n\n- a〔1〕\n\n## 分かっていないこと\n\nない\n\n## 出典\n\n1. [x](https://example.com/)\n", "--max-chars", "1")
        self.assertEqual(r.returncode, 0)
        self.assertIn("注意：本文が", r.stdout)

    def test_bad_arguments(self):
        r = run("check_report.py", "no-such-file.md")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
