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
| 変換の型の検査、リント、テスト | `npm ci`の後に`npm run check:types`、`npm run lint`、`npm run build`、`npm test` | `renderer/` |
| プラグインの検証 | `npm ci`の後に`node_modules/.bin/claude plugin validate ../..` | `ci/plugin-validate/` |

原稿の点検（`check_report.py`）は、Pythonの標準ライブラリーだけで書く。HTMLへの変換は、`renderer/`（TypeScriptとReact）で書き、`npm run build` で `skills/research-report/scripts/render.mjs` と `assets/report.css` を作る。この2つは生成したファイルなので、手で直さない。

## git操作

**gitを操作しない**。次の操作は、すべて人間が行う。人間が明示的に依頼したときだけ実行する。

- ブランチの作成・切り替え
- `add`、`commit`、`push`、`merge`、`rebase`、`reset`、`stash`
- PRの作成

コードの変更は、作業ツリーに残すところまでで止める。状態を確認する読み取り専用のコマンド（`git status`、`git log`、`git diff`など）は実行してよい。

## ドキュメントとコードの食い違い

**ドキュメントと既存のコードが食い違うときは、コードの書き方に従う**。READMEや注記の説明が古いまま残っていることがあるため、動いているコードを正とする。

見つけた食い違いは、その場で黙って直さず、作業の最後の返答ですべて挙げる。ドキュメントを直すかどうかは、人間が決める。

## 規約

- **コミットメッセージ**：日本語。1行目に`feat:`などの種別prefixを付ける（`feat`、`fix`、`refactor`、`perf`、`chore`、`docs`、`test`、`ci`）。
- **Issue**：タイトルに種別prefixを付ける。本文は`.github/ISSUE_TEMPLATE/`のテンプレート（`機能追加.md`か`バグ修正.md`）を選び、その見出し構成のまま全項目を埋める。調査タスクは`機能追加.md`を使う。
- **PR**：`.github/pull_request_template.md`の見出し構成のまま全項目を埋める。
- **コードのコメント・ドキュメント文字列**：日本語で書く。
- **実在の調査を入れない**：テストの入力（`tests/fixtures/`）と、READMEやドキュメントの例は、架空の題材にする。実在のページの本文や、実際に作ったレポートはリポジトリに入れない。
- **見た目はコードで決める**：レポートの見た目は、`renderer/src/`でplain-uiの部品を置いて決める。部品の見た目を上書きしない（`className`には、plain-uiの部品の説明が許す配置や揃えだけを渡す）。部品にない要素のクラスは、`npm run lint`（plain-uiのリント）を通す。
- **スキルの手順**：`skills/research-report/SKILL.md`の本文は500行以内に収め、細かい手順は`references/`に置く。
