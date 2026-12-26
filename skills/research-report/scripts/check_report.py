#!/usr/bin/env python3
"""調査レポートの原稿（Markdown）を、AI を使わずに点検する。

使い方:
    python3 check_report.py <report.md> [--texts <出典の本文のフォルダー>] [--max-chars 4000]

見ること：
- 誤り（終了コード1）
  - `# ` の見出しが1つでない
  - `## 結論` か `## 出典` がない
  - 本文かリード文の `〔3〕` が、出典の一覧にない番号を指している
  - `〔1〜3〕` のように、出典の番号として読まれない書き方をしている（HTMLでリンクにならない）
  - 中身のない節、消し忘れた案内のコメント（`<!--`）
  - `--texts` を渡したとき、`原文："..."` の文が、どの出典の本文にも見つからないか、引用符がなくて照合できない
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
# 出典の番号の書き方。HTMLへの変換（render.mjs）と同じく、半角の数字を「、」か「,」で区切ったものだけを番号と読む
CITE = re.compile(r"〔([0-9]+(?:\s*[、,]\s*[0-9]+)*)〕")
CITE_LIKE = re.compile(r"〔\s*[0-9０-９]+(?:[\s、,，・/／〜～~–—-]+[0-9０-９]+)*\s*〕")
QUOTE_LABEL = re.compile(r"原文(?:\*\*)?[：:](?:\*\*)?\s*")
QUOTE_PAIRS = {'"': '"', "“": "”", "「": "」", "『": "』"}
# 引用の続きの行とみなさない行。空行、見出し、表、箇条書きの次の項目
QUOTE_BREAK = re.compile(r"^[\s>]*(?:$|[#|]|[-*+]\s|\d+[.)]\s)")


def norm(text: str) -> str:
    """照合のために、字形と空白と引用符の違いをならす。"""
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    text = re.sub(r"-\s*\n\s*", "", text)  # 行末のハイフンで切れた語をつなぐ
    return re.sub(r"\s+", "", text).lower()


def closing(text: str) -> int | None:
    """text の先頭にある開きの引用符と組になる、閉じの引用符の位置を返す。なければ None。"""
    opener, closer = text[:1], QUOTE_PAIRS.get(text[:1])
    if not closer:
        return None
    end, depth = None, 0
    for i, c in enumerate(text):
        if opener == closer:
            if c == opener:
                # 前が空白か開きの括弧で、後ろに文字が続くものを開き、ほかを閉じとみなす
                opens = (i == 0 or text[i - 1].isspace() or text[i - 1] in "([") and not text[i + 1 : i + 2].isspace()
                depth += 1 if opens else -1
        else:
            # 「…」の中の "…" や「…」で途中で切らない
            depth += (c == opener) - (c == closer)
        if depth == 0:
            end = i
            break
    if end is not None and opener == closer and text[end + 1 : end + 2].isalnum():
        # 「"市は"重点"を置く"」のように空白で区切らない文では、開きと閉じを見分けられない。引用の途中とみなし、最後の引用符までを取る
        end = text.rfind(closer)
    return end


def find_quotes(lines: list[str]) -> list[tuple[int, str | None]]:
    """`原文：` の引用を (行番号, 引用した文) で返す。引用した文を取り出せないときは None にする。"""
    found: list[tuple[int, str | None]] = []
    for i, line in enumerate(lines):
        labels = list(QUOTE_LABEL.finditer(line))
        for k, label in enumerate(labels):
            last = k + 1 == len(labels)
            block = [line[label.end() : None if last else labels[k + 1].start()]]
            if last:
                # 引用が続きの行にまたがることがある
                for following in lines[i + 1 :]:
                    if QUOTE_BREAK.match(following) or QUOTE_LABEL.search(following):
                        break
                    block.append(re.sub(r"^[\s>]+", "", following))
            text = "\n".join(block).lstrip()
            end = closing(text)
            if end:
                found.append((i + 1, text[1:end]))
            elif text[:1] in QUOTE_PAIRS or not line[: label.start()].strip(" >-*"):
                # 行の頭の「原文：」は引用の書き方なので、引用符がなければ知らせる。文の途中の「原文：」は、ふつうの語とみなす
                found.append((i + 1, None))
    return found


def check(md: str, texts: list[str] | None, max_chars: int) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    lines = md.splitlines()

    h1 = 0
    preamble: list[str] = []
    sections: list[tuple[str, int, list[str]]] = []
    in_code = False
    for i, l in enumerate(lines, 1):
        if l.strip().startswith("```"):
            in_code = not in_code
        if re.match(r"^#\s+\S", l) and not in_code:
            h1 += 1
        m = re.match(r"^##\s+(.*)$", l)
        if m and not in_code:
            sections.append((m.group(1).strip(), i, []))
        elif sections:
            sections[-1][2].append(l)
        else:
            preamble.append(l)
        if "<!--" in l and not in_code:
            errors.append(f"L{i}: 案内のコメント（<!-- -->）が残っている")
    if h1 != 1:
        errors.append(f"`# ` の見出しは1つにする（いま {h1}個）")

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
    cited_text = "\n".join([*preamble, body_text])
    used: set[int] = set()
    for m in CITE_LIKE.finditer(cited_text):
        if not CITE.fullmatch(m.group(0)):
            errors.append(f"本文の{m.group(0)}は、出典の番号として読まれない。〔1、2、3〕のように、半角の番号を「、」で区切る")
            continue
        for num in re.split(r"\s*[、,]\s*", m.group(0)[1:-1]):
            used.add(int(num))
    for num in sorted(used - set(sources)):
        errors.append(f"本文の〔{num}〕が、出典の一覧にない")
    for num in sorted(set(sources) - used):
        warnings.append(f"出典{num}を本文で使っていない")

    chars = len(re.sub(r"\s", "", body_text))
    if chars > max_chars:
        warnings.append(f"本文が {chars}字ある（目安 {max_chars}字まで）。結論に効かない段落を削る")

    quotes = find_quotes(lines)
    unmatched = 0
    if texts is not None:
        corpus = [norm(t) for t in texts]
        for i, q in quotes:
            if q is None:
                unmatched += 1
                errors.append(f"L{i}: 原文の引用符がないか、閉じていないため、照合できない。原文を \"...\" で囲む")
            elif not any(norm(q) in c for c in corpus):
                unmatched += 1
                errors.append(f"L{i}: 原文の引用が、出典の本文に見つからない：{' '.join(q.split())[:40]}")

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
