#!/usr/bin/env python3
"""調査レポートの原稿（Markdown）を、plain-ui の部品で組んだ1ファイルの HTML にする。

使い方:
    python3 render.py <report.md> <出力.html> [--date YYYY-MM-DD]

AI はレポートを Markdown で書くところまでを行い、HTML はこのスクリプトだけで作る。
デザインの決まりや部品の作り方を、レポートのたびに AI が読みに行かずに済むようにするためである。
外部のライブラリーは使わない（Python の標準ライブラリーだけ）。

Markdown の要素と plain-ui の部品の対応は references/components.md に書く。要点：
- `# ` ページ見出し（1個）。直後の段落はリード文になる
- `## ` 節（4個以上なら目次を付ける）、`### ` `#### ` 小見出し
- 段落、箇条書き（`- ` と `1. `、2段まで）、表（数値の列は右寄せ）、コードブロック、`---`（区切り線）
- `> [!NOTE]` `> [!TIP]` `> [!IMPORTANT]` `> [!WARNING]` `> [!CAUTION]` は Banner
- `> 原文："..."` は引用の面（Card と Badge）、`> 補足：...` は neutral の Banner
- 行内：`**太字**`、`` `コード` ``、`[文字](URL)`、裸の URL、出典の番号 `〔1〕` `〔1、3〕`、根拠の場所 `〔p.5 §3.2〕`
- `## 出典` の番号付きリストは出典の一覧になり、`〔1〕` からそこへ飛べる
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import components as ui  # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"

SOURCES_HEADING = "出典"
CALLOUTS = {"NOTE": "info", "TIP": "success", "IMPORTANT": "interactive", "WARNING": "warning", "CAUTION": "danger"}
NUM_CELL = re.compile(r"^[\s(（]*[-+−±]?[¥$￥]?[\d.,]+\s*(%|％|pt|ms|s|x|×|倍|件|人|円|万円|億円|万|億|社|校|回|日|年|か月|ヶ月|M|B|K|k)?[\s)）]*$")
CITE_NUMS = re.compile(r"^\d+(\s*[、,]\s*\d+)*$")
LIST_ITEM = re.compile(r"^(\s*)([-*]|\d+[.)])\s+(.*)$")
BLOCK_START = re.compile(r"^\s*(#{1,4}\s|>|\||```|[-*]\s|\d+[.)]\s)")


# ---- 行内 ----

def inline(text: str) -> str:
    """行内の記法を HTML にする。コードとリンクは先に退避し、中身を他の記法で崩さない。"""
    keep: list[str] = []

    def stash(fragment: str) -> str:
        keep.append(fragment)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: stash(ui.inline_code(m.group(1))), text)
    text = ui.esc(text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+|#[^)\s]+)\)",
        lambda m: stash(ui.text_link(html.unescape(m.group(2)), m.group(1))),
        text,
    )
    text = re.sub(
        r"(?<![\"'=])(https?://[^\s<>）」』、。\x00]+)",
        lambda m: stash(ui.text_link(html.unescape(m.group(1)), m.group(1))),
        text,
    )

    def cite(m: re.Match) -> str:
        body = m.group(1)
        if CITE_NUMS.match(body):
            nums = re.split(r"\s*[、,]\s*", body)
            links = "、".join(ui.text_link(f"#src-{n}", n, external=False) for n in nums)
            return stash(f'<span class="text-sm">〔{links}〕</span>')
        return stash(ui.location(body))

    text = re.sub(r"〔([^〕]+)〕", cite, text)
    text = re.sub(r"\*\*(.+?)\*\*", lambda m: ui.strong(m.group(1)), text)
    while "\x00" in text:
        text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
    return text


def plain(text: str) -> str:
    """title 要素などに使う、記法と HTML を取り除いた文字列。"""
    return re.sub(r"<[^>]+>", "", inline(text)).replace("（新しいタブで開く）", "")


# ---- ブロック ----

def split_cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


def render_table(rows: list[str]) -> str:
    head = split_cells(rows[0])
    has_rule = len(rows) > 1 and re.match(r"^\s*\|?\s*:?-{3,}", rows[1])
    body = [split_cells(r) for r in (rows[2:] if has_rule else rows[1:])]
    # 値がすべて数値の列は、見出しも右寄せにする（1列目は行の見出しなので除く）
    numeric = {
        i for i in range(1, len(head))
        if body and all(i < len(r) and NUM_CELL.match(r[i]) for r in body)
    }
    body = [r + [""] * (len(head) - len(r)) for r in body]
    return ui.table([inline(c) for c in head], [[inline(c) for c in r] for r in body], numeric)


def render_quote(lines: list[str]) -> str:
    first = lines[0].strip() if lines else ""
    m = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", first)
    if m:
        rest = ([m.group(2)] if m.group(2) else []) + lines[1:]
        return ui.banner(CALLOUTS[m.group(1)], paragraphs(rest))
    text = " ".join(l.strip() for l in lines).strip()
    m = re.match(r"^原文[：:]\s*(.*)$", text)
    if m:
        body = m.group(1)
        # 英語の引用は、読み上げで英語として読ませる
        ascii_ratio = sum(c.isascii() for c in body) / max(len(body), 1)
        return ui.quote("原文", inline(body), lang="en" if ascii_ratio > 0.8 else None)
    m = re.match(r"^論文外の補足[：:]\s*(.*)$", text)
    if m:
        return ui.banner("warning", f"<p>論文外の補足：{inline(m.group(1))}</p>")
    m = re.match(r"^補足[：:]\s*(.*)$", text)
    if m:
        return ui.banner("neutral", f"<p>{inline(m.group(1))}</p>")
    return ui.quote("引用", paragraphs(lines))


def paragraphs(lines: list[str]) -> str:
    """空行で区切った行のまとまりを、飾りのない <p> にする（Banner の中など、外側が文字の大きさを決める場所）。"""
    out, buf = [], []
    for l in lines + [""]:
        if l.strip():
            buf.append(l.strip())
        elif buf:
            out.append(f"<p>{inline(join_lines(buf))}</p>")
            buf = []
    return "".join(out)


def join_lines(buf: list[str]) -> str:
    """日本語の行どうしは空白なしで、英語の行どうしは空白でつなぐ。"""
    out = buf[0] if buf else ""
    for b in buf[1:]:
        sep = "" if re.search(r"[　-鿿＀-￯]$", out) else " "
        out += sep + b
    return out


def render_list(lines: list[str]) -> str:
    """2段までの入れ子に対応した箇条書き。"""
    out: list[str] = []
    stack: list[tuple[int, str]] = []
    for line in lines:
        m = LIST_ITEM.match(line)
        if not m:
            if out:
                out[-1] = out[-1].removesuffix("</li>") + inline(line.strip()) + "</li>"
            continue
        indent, marker, content = len(m.group(1).replace("\t", "    ")), m.group(2), m.group(3)
        ordered = marker[0].isdigit()
        if not stack or indent > stack[-1][0]:
            if stack and out and out[-1].endswith("</li>"):
                out[-1] = out[-1].removesuffix("</li>")
            out.append(ui.list_open(ordered))
            stack.append((indent, "ol" if ordered else "ul"))
        else:
            while len(stack) > 1 and indent < stack[-1][0]:
                _, t = stack.pop()
                out.append(f"</{t}></li>")
        out.append(f"<li>{inline(content)}</li>")
    while stack:
        _, t = stack.pop()
        out.append(f"</{t}>" + ("</li>" if stack else ""))
    return "".join(out)


def parse_source(text: str) -> tuple[str, str, str]:
    """出典の1項目 `[題](URL) — サイトの名前、日付` を (題, URL, 残り) に分ける。"""
    m = re.match(r"^\[([^\]]+)\]\((https?://[^)\s]+)\)\s*(?:[—–-]+|：|:)?\s*(.*)$", text)
    if m:
        return m.group(1), m.group(2), m.group(3)
    return text, "", ""


def render_sources(lines: list[str]) -> str:
    items = []
    n = 0
    for line in lines:
        m = LIST_ITEM.match(line)
        if not m:
            continue
        n += 1
        title, url, rest = parse_source(m.group(3))
        items.append((str(n), inline(title) if not url else ui.esc(title), url, inline(rest) if rest else ""))
    return ui.source_list(items)


# ---- 全体 ----

class Doc:
    def __init__(self) -> None:
        self.title = "調査レポート"
        self.lead = ""
        self.preamble: list[str] = []
        self.sections: list[tuple[str, str, list[str]]] = []  # (id, 見出しのHTML, 本文の断片)
        self.source_count = 0


def parse(md: str) -> Doc:
    doc = Doc()
    lines = md.splitlines()
    cur = doc.preamble
    in_sources = False
    expect_lead = False
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            cur.append(ui.code_block("\n".join(buf)))
            expect_lead = False
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                doc.title = text
                expect_lead = True
            elif level == 2:
                sid = f"s{len(doc.sections) + 1}"
                doc.sections.append((sid, inline(text), []))
                cur = doc.sections[-1][2]
                in_sources = text == SOURCES_HEADING
                expect_lead = False
            else:
                cur.append(ui.sub_heading(level, inline(text)))
                expect_lead = False
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", s):
            cur.append(ui.separator())
            i += 1
            continue
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            cur.append(render_quote(buf))
            expect_lead = False
            continue
        if s.startswith("|"):
            buf = []
            while i < n and lines[i].strip().startswith("|"):
                buf.append(lines[i])
                i += 1
            cur.append(render_table(buf))
            expect_lead = False
            continue
        if LIST_ITEM.match(line):
            buf = []
            while i < n and lines[i].strip() and (LIST_ITEM.match(lines[i]) or lines[i].startswith((" ", "\t"))):
                buf.append(lines[i])
                i += 1
            if in_sources:
                cur.append(render_sources(buf))
                doc.source_count += sum(1 for b in buf if LIST_ITEM.match(b) and not b.startswith((" ", "\t")))
            else:
                cur.append(render_list(buf))
            expect_lead = False
            continue
        buf = []
        while i < n and lines[i].strip() and not BLOCK_START.match(lines[i]):
            buf.append(lines[i].strip())
            i += 1
        text = join_lines(buf)
        if expect_lead and not doc.sections and not doc.lead:
            doc.lead = inline(text)
        else:
            cur.append(ui.paragraph(inline(text)))
        expect_lead = False
    return doc


def build_page(doc: Doc, today: str) -> str:
    header = [ui.page_heading(inline(doc.title))]
    if doc.lead:
        header.append(ui.lead(doc.lead))
    info = f"作成日：{today}"
    if doc.source_count:
        info += f"　出典：{doc.source_count}件"
    header.append(ui.meta(info))
    parts = ['<header class="space-y-2">' + "".join(header) + "</header>"]
    if len(doc.sections) >= 4:
        parts.append(ui.toc([(sid, head) for sid, head, _ in doc.sections]))
    if doc.preamble:
        parts.append('<div class="space-y-4">' + "".join(doc.preamble) + "</div>")
    for sid, head, frags in doc.sections:
        parts.append(ui.section(sid, ui.section_heading(sid, head) + "".join(frags)))
    page = (ASSETS / "page.html").read_text(encoding="utf-8")
    css = (ASSETS / "tokens.css").read_text(encoding="utf-8") + "\n" + (ASSETS / "utilities.css").read_text(encoding="utf-8")
    return (
        page.replace("{{TITLE}}", ui.esc(plain(doc.title)))
        .replace("{{CSS}}", css)
        .replace("{{BODY}}", "\n".join(parts))
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="調査レポートの Markdown を plain-ui の HTML にする")
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    ap.add_argument("--date", default=date.today().isoformat(), help="作成日（省くと今日）")
    args = ap.parse_args()
    if not args.src.is_file():
        print(f"見つからない：{args.src}", file=sys.stderr)
        return 2
    doc = parse(args.src.read_text(encoding="utf-8"))
    args.dst.write_text(build_page(doc, args.date), encoding="utf-8")
    print(f"書き出し：{args.dst}（節 {len(doc.sections)}個、出典 {doc.source_count}件）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
