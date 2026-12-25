#!/usr/bin/env bash
# claude.aiなどのアプリにアップロードする、スキルのzipを作る。
#
# 使い方: scripts/build-zip.sh <出力のzipのパス>
#
# zipの一番上に research-report/ のフォルダーが来るようにする（アプリがその形を求めるため）。
# 作ったあと、zipを空のフォルダーに展開し、中のファイルだけで HTML への変換と原稿の点検が動くかを確かめる。
# render.mjs は md-renderer で plain-ui と React、CSS まで1ファイルにまとめたものなので、npm のパッケージがなくても動くはずである。
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "使い方: scripts/build-zip.sh <出力のzipのパス>" >&2
  exit 2
fi

root="$(cd "$(dirname "$0")/.." && pwd)"
# 出力先のフォルダーがないまま cd が失敗すると、書き出し先が / の直下になるため、先に作る
mkdir -p "$(dirname "$1")"
out="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
rm -f "$out"

# __pycache__ はスクリプトを手元で動かしたときにできるもので、スキルには要らないため除く
(cd "$root/skills" && zip -qr -X "$out" research-report -x '*/__pycache__/*' '*.pyc' '*/.DS_Store')
unzip -l "$out"

# スキルを動かすのに要るファイルが入っているか。
# unzip の出力を grep -q にパイプで渡すと、grep が先に終わったときに unzip が失敗し、pipefail で「ない」と誤るため、一覧を先に取る
names="$(unzip -Z1 "$out")"
for f in SKILL.md scripts/render.mjs scripts/check_report.py; do
  if ! grep -qxF "research-report/$f" <<< "$names"; then
    echo "zipに research-report/$f がない" >&2
    exit 1
  fi
done

# 展開したスキルだけで動くか
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
unzip -q "$out" -d "$work"
node "$work/research-report/scripts/render.mjs" "$root/tests/fixtures/report.md" "$work/report.html" --date 2026-12-02
grep -q '<title>' "$work/report.html"
python3 "$work/research-report/scripts/check_report.py" "$root/tests/fixtures/report.md" --texts "$root/tests/fixtures/sources"
echo "zipを作り、展開したスキルだけで動くことを確かめた：$out"
