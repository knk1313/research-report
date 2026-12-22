# AGENTS.md

このファイルは、このリポジトリで動くAIコーディングエージェント（Claude Code、OpenAI Codexなど）が共通で参照する**禁止事項と最低限のチェック**を集めた索引である。

- **Claude Code**：ルートの`CLAUDE.md`が`@AGENTS.md`で取り込む
- **OpenAI Codex**：ルートの`AGENTS.md`を直接読み込む

本ファイルは、AIが**コードを書く・直す・出す**ときに踏み外してはいけない事項に絞る。

## プロジェクト概要

`README.md`を参照（技術スタック・ディレクトリ構成）。

## コマンド

| 用途 | コマンド | 実行する場所 |
| --- | --- | --- |
| テスト | `python3 -m unittest discover -s tests` | リポジトリのルート |
| スクリプトの構文 | `python3 -m py_compile skills/research-report/scripts/*.py` | リポジトリのルート |
| アプリに上げるzipを作って動かす | `scripts/build-zip.sh dist/research-report.zip` | リポジトリのルート |
| プラグインの検証 | `npm ci`の後に`node_modules/.bin/claude plugin validate ../..` | `ci/plugin-validate/` |

原稿の点検（`check_report.py`）は、Pythonの標準ライブラリーだけで書く。HTMLへの変換（`skills/research-report/scripts/render.mjs`）は、別のリポジトリの[md-renderer](https://github.com/knk1313/md-renderer)で作ったファイルなので、手で直さない。変換を変えるときはmd-rendererで直し、`node build.mjs --out <このリポジトリ>/skills/research-report/scripts` で書き出す。

## git操作

**gitを操作しない**。次の操作は、すべて人間が行う。人間が明示的に依頼したときだけ実行する。

- ブランチの作成・切り替え
- `add`、`commit`、`push`、`merge`、`rebase`、`reset`、`stash`
- PRの作成

コードの変更は、作業ツリーに残すところまでで止める。状態を確認する読み取り専用のコマンド（`git status`、`git log`、`git diff`など）は実行してよい。

## ドキュメント

**ドキュメントと既存のコードが食い違うときは、動いているコードを正とする**。

- コードを変えたら、それを説明するドキュメントも同じ変更の中で直す
- ほかの食い違いは、正しい中身がコードから確かめられ、1つの節に収まるなら、その場で直して返答に書く
- コードのほうが誤りかもしれないもの、方針や仕様を変えるもの、1つの節を超えるものは直さず、最後の返答で挙げる
- 情報を増やしすぎない。コードを読めばわかることは書かず、ほかの文書にあることはリンクにする。書き足す前に、古い記述を消せないか見る
- Markdownの文書は、AGENTS.mdを含め、1ファイル10,000文字以内にする（数え方：UTF-8のロケールで`wc -m`）。新しく超えるなら削るか、ファイルを分けてリンクする。すでに超えているファイルは、触っても文字数を増やさない

## 規約

- **コミットメッセージ**：日本語。1行目に`feat:`などの種別prefixを付ける（`feat`、`fix`、`refactor`、`perf`、`chore`、`docs`、`test`、`ci`）。
- **Issue**：タイトルに種別prefixを付ける。本文は`.github/ISSUE_TEMPLATE/`のテンプレート（`機能追加.md`か`バグ修正.md`）を選び、その見出し構成のまま全項目を埋める。調査タスクは`機能追加.md`を使う。
- **PR**：`.github/pull_request_template.md`の見出し構成のまま全項目を埋める。
- **コードのコメント・ドキュメント文字列**：日本語で書く。
- **実在の調査を入れない**：テストの入力（`tests/fixtures/`）と、READMEやドキュメントの例は、架空の題材にする。実在のページの本文や、実際に作ったレポートはリポジトリに入れない。
- **見た目はコードで決める**：レポートの見た目は、md-rendererのplain-uiのテーマで決める。このリポジトリでは見た目を変えない。
- **スキルの手順**：`skills/research-report/SKILL.md`の本文は500行以内に収め、細かい手順は`references/`に置く。

## リリース

版の付け方は[README.md](README.md)の「バージョン管理」に従う。`skills/`を変えるPRの中で`.claude-plugin/plugin.json`の`version`も上げる。上げ忘れは、CIの`version`のジョブが止める。

1. 前の版からの変更を見て、上げる桁を決め、PRの中で`version`を上げる
2. PRを`main`にマージする。`.github/workflows/release.yml`が、同じ版のタグとReleaseを作り、スキルのzip（`research-report-vX.Y.Z.zip`）を添付する。タグは手で打たない
3. Releaseができ、zipが添付されたことを確かめる
4. 変更点の本文は、マージしたPRの一覧から自動で作られる。利用者に伝えることがあれば、「何が不便で、何を変えたか」を書き足す。原稿の記法の削除や意味の変更を含むときは、冒頭にその旨と移行の方法を書く
