#!/usr/bin/env python3
"""調査レポートの原稿（Markdown）を、AI を使わずに点検する。

使い方:
    python3 check_report.py <report.md> [--texts <出典の本文のフォルダー>] [--max-chars 4000]

見ること：
- 誤り（終了コード1）
  - `# ` の見出しが1つでない
  - `## 結論` か `## 出典` がない
  - 本文の `〔3〕` が、出典の一覧にない番号を指している
  - 中身のない節、消し忘れた案内のコメント（`<!--`）
  - `--texts` を渡したとき、`原文："..."` の文が、どの出典の本文にも見つからない
- 注意（終了コード0のまま、表示だけ）
  - 本文で一度も使っていない出典、URL のない出典
  - 本文（出典の一覧を除く）の文字数が `--max-chars` を超えている
  - `## 分かっていないこと` がない
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

REQUIRED = ("結論", "出典")
RECOMMENDED = ("分かっていないこと",)


def norm(text: str) -> str:
    """照合のために、字形と空白と引用符の違いをならす。"""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    text = re.sub(r"-\s*\n\s*", "", text)  # 行末のハイフンで切れた語をつなぐ
    return re.sub(r"\s+", "", text).lower()


def check(md: str, texts: list[str] | None, max_chars: int) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    lines = md.splitlines()

    h1 = [i for i, l in enumerate(lines, 1) if re.match(r"^#\s+\S", l)]
    if len(h1) != 1:
        errors.append(f"`# ` の見出しは1つにする（いま {len(h1)}個）")

    sections: list[tuple[str, int, list[str]]] = []
    in_code = False
    for i, l in enumerate(lines, 1):
        if l.strip().startswith("```"):
            in_code = not in_code
        m = re.match(r"^##\s+(.*)$", l)
        if m and not in_code:
            sections.append((m.group(1).strip(), i, []))
        elif sections:
            sections[-1][2].append(l)
        if "<!--" in l and not in_code:
            errors.append(f"L{i}: 案内のコメント（<!-- -->）が残っている")

    names = [s[0] for s in sections]
    for req in REQUIRED:
        if req not in names:
            errors.append(f"`## {req}` の節がない")
    for rec in RECOMMENDED:
        if rec not in names:
            warnings.append(f"`## {rec}` の節がない。分かっていないことがなければ、その旨を一文で書く")
    for name, line, body in sections:
        if not any(b.strip() for b in body):
            errors.append(f"L{line}: `## {name}` の中身がない")

    # 出典の一覧
    sources: dict[int, str] = {}
    for name, line, body in sections:
        if name != "出典":
            continue
        n = 0
        for b in body:
            m = re.match(r"^(\d+)[.)]\s+(.*)$", b)
            if m:
                n += 1
                if int(m.group(1)) != n:
                    errors.append(f"出典の番号が順番になっていない（{n}番目が {m.group(1)}）")
                sources[n] = m.group(2)
                if not re.search(r"\]\(https?://", m.group(2)):
                    warnings.append(f"出典{n}に URL がない（本や紙の資料なら、そのままでよい）")

    # 本文の出典の番号
    body_lines = []
    for name, line, body in sections:
        if name != "出典":
            body_lines += body
    body_text = "\n".join(body_lines)
    used: set[int] = set()
    for m in re.finditer(r"〔(\d+(?:\s*[、,]\s*\d+)*)〕", body_text):
        for num in re.split(r"\s*[、,]\s*", m.group(1)):
            used.add(int(num))
    for num in sorted(used - set(sources)):
        errors.append(f"本文の〔{num}〕が、出典の一覧にない")
    for num in sorted(set(sources) - used):
        warnings.append(f"出典{num}を本文で使っていない")

    chars = len(re.sub(r"\s", "", body_text))
    if chars > max_chars:
        warnings.append(f"本文が {chars}字ある（目安 {max_chars}字まで）。結論に効かない段落を削る")

    # 開きの記号に対応する閉じの記号で切り（「…」の中の "…" で途中で切らない）、1行の引用をすべて見る
    quote_re = re.compile(r"原文[：:]\s*(?:\"(.+?)\"|“(.+?)”|「(.+?)」)")
    quotes = [(i, m.group(m.lastindex)) for i, l in enumerate(lines, 1) for m in quote_re.finditer(l)]
    unmatched = 0
    if texts is not None:
        corpus = [norm(t) for t in texts]
        for i, q in quotes:
            if not any(norm(q) in c for c in corpus):
                unmatched += 1
                errors.append(f"L{i}: 原文の引用が、出典の本文に見つからない：{q[:40]}")

    stats = {"sections": len(sections), "sources": len(sources), "chars": chars, "quotes": len(quotes), "unmatched": unmatched}
    return errors, warnings, stats


def main() -> int:
    ap = argparse.ArgumentParser(description="調査レポートの原稿を点検する")
    ap.add_argument("report", type=Path)
    ap.add_argument("--texts", type=Path, help="出典の本文を保存したフォルダー（.txt と .md を読む）")
    ap.add_argument("--max-chars", type=int, default=4000)
    args = ap.parse_args()
    if not args.report.is_file():
        print(f"見つからない：{args.report}", file=sys.stderr)
        return 2
    texts = None
    if args.texts:
        if not args.texts.is_dir():
            print(f"フォルダーが見つからない：{args.texts}", file=sys.stderr)
            return 2
        texts = [p.read_text(encoding="utf-8", errors="replace") for p in sorted(args.texts.iterdir()) if p.suffix in (".txt", ".md")]
    errors, warnings, st = check(args.report.read_text(encoding="utf-8"), texts, args.max_chars)
    for e in errors:
        print(f"誤り：{e}")
    for w in warnings:
        print(f"注意：{w}")
    quote_part = f"、原文の引用 {st['quotes']}件" + (f"（不一致 {st['unmatched']}件）" if texts is not None else "（照合なし）")
    print(f"節 {st['sections']}個、出典 {st['sources']}件、本文 {st['chars']}字{quote_part}、誤り {len(errors)}件、注意 {len(warnings)}件")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
