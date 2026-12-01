#!/usr/bin/env python3
"""plain-ui の tokens.css から、色の変数だけを写して assets/tokens.css を作り直す。

使い方:
    python3 sync_plain_ui.py <plain-uiのチェックアウト> [--commit <コミットのSHA>]

plain-ui の tokens.css は Tailwind v4 の入力（@import、@source、@theme など）を含むため、
そのままでは1ファイルの HTML に入れられない。ここでは次の3つの塊だけを抜き出す。
- ライトの `:root { ... }`
- OS がダークのときの `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ... } }`
- 固定のダークの `:root[data-theme="dark"] { ... }`

アクセント（data-accent）の塊は、レポートでは使わないので写さない。
レポートの見た目は plain-ui の変数の名前（--background、--muted-foreground など）だけに頼るので、
plain-ui の色が変わったら、このスクリプトを流し直すだけで追従できる。
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def find_block(css: str, start: int) -> tuple[int, int]:
    """start の位置にある `{` から、対応する `}` までの範囲を返す。"""
    open_at = css.index("{", start)
    depth = 0
    for i in range(open_at, len(css)):
        if css[i] == "{":
            depth += 1
        elif css[i] == "}":
            depth -= 1
            if depth == 0:
                return open_at, i
    raise ValueError("波かっこが閉じていない")


def extract(css: str) -> str:
    # コメントを先に消す。コメントの中の波かっこで数え違えないため
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    parts: list[str] = []

    m = re.search(r"(?m)^:root\s*\{", css)
    if not m:
        raise ValueError("ライトの :root が見つからない")
    a, b = find_block(css, m.start())
    parts.append(":root {" + css[a + 1:b] + "}")

    m = re.search(r"(?m)^@media \(prefers-color-scheme: dark\)\s*\{\s*:root:not\(\[data-theme=\"light\"\]\)\s*\{", css)
    if not m:
        raise ValueError("ダークの @media が見つからない")
    a, b = find_block(css, m.start())
    parts.append("@media (prefers-color-scheme: dark) {" + css[a + 1:b] + "}")

    m = re.search(r"(?m)^:root\[data-theme=\"dark\"\]\s*\{", css)
    if not m:
        raise ValueError("固定のダークの :root が見つからない")
    a, b = find_block(css, m.start())
    parts.append(':root[data-theme="dark"] {' + css[a + 1:b] + "}")

    out = "\n\n".join(parts)
    # 空行が続くところを1行にまとめる
    out = re.sub(r"\n\s*\n+", "\n", out)
    return out.strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plain_ui", type=Path, help="plain-ui のチェックアウトのパス")
    ap.add_argument("--commit", help="写したコミットの SHA。省くと git で調べる")
    ap.add_argument("--out", type=Path, default=ASSETS / "tokens.css")
    args = ap.parse_args()

    src = args.plain_ui / "tokens" / "tokens.css"
    if not src.is_file():
        print(f"見つからない：{src}", file=sys.stderr)
        return 2
    commit = args.commit
    if not commit:
        r = subprocess.run(["git", "-C", str(args.plain_ui), "rev-parse", "HEAD"], capture_output=True, text=True)
        commit = r.stdout.strip() if r.returncode == 0 else "不明"
    body = extract(src.read_text(encoding="utf-8"))
    header = (
        "/*\n"
        " * このファイルは scripts/sync_plain_ui.py が作る。手で編集しない。\n"
        f" * 出典：knk1313/plain-ui の tokens/tokens.css（コミット {commit}）\n"
        " * 色の変数だけを写している。使い方は references/components.md。\n"
        " */\n"
    )
    args.out.write_text(header + body, encoding="utf-8")
    print(f"書き出し：{args.out}（plain-ui {commit[:7]}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
