# research-report

あるテーマや問いについて調べ、出典つきの日本語のレポート（HTML）にまとめるClaude Codeのスキルです。[paper-analysis](https://github.com/knk1313/paper-analysis)を、論文1本に限らない調査に広げたものです。

- AIは、調べてMarkdownの原稿を書くところまでを行います
- HTMLは、スクリプト（`render.mjs`）が[plain-ui](https://github.com/knk1313/plain-ui)のReactの部品（npmの`@knk1313/plain-ui`）で組みます。デザインの決まりをレポートのたびにAIが読みに行かないので、トークンを使わず、見た目もぶれません
- 観点が多い広い問いは、先に計画を立て、担当（サブエージェント）を3〜5本、並列に立てて集めます。担当の数と1本ごとの上限を先に決め、結論に効かない調べものを省きます
- 結論を先に書き、本文は4000字を目安に絞ります。事実の文には出典の番号を付け、出典の一覧へリンクします
- 原稿は、スクリプト（`check_report.py`）で点検します。節がそろっているか、出典の番号が一覧にあるか、引用が保存した出典の本文にあるかを調べます

## 入れ方

### Claude Code

```text
/plugin marketplace add knk1313/research-report
/plugin install research-report@research-report
```

このリポジトリは非公開なので、入れるには、このリポジトリを読めるGitHubの認証（`gh auth login`やgitの認証情報）が要ります。新しい版を使うときは、`/plugin marketplace update research-report`でマーケットプレイスを更新します。

日本語の校正も行うときは、[docs-rules](https://github.com/knk1313/docs-rules)も入れてください。

### claude.aiなどのアプリ

[Releases](https://github.com/knk1313/research-report/releases)から`research-report-vX.Y.Z.zip`を取得し、アプリのスキルの設定でアップロードします。新しい版を使うときは、新しい版のzipをアップロードし直します。zipは、リリースを公開したときにGitHub Actionsが作ります。

HTMLへの変換にNode.js 18以上を使います。アプリの実行環境にNode.jsがないときは、原稿のMarkdownを渡すところで止まります。

手元でzipを作るときは、リポジトリのルートで次を実行します。zipを空のフォルダーに展開し、中のファイルだけで変換と点検が動くかも確かめます。

```bash
scripts/build-zip.sh dist/research-report.zip
```

## 使い方

```text
地方自治体のオープンデータの公開状況を調べてまとめて
〇〇と△△のサービスを、料金と機能で比べて
住民の声から地域の課題を抽出する研究の先行研究を洗い出して
```

スキルが使われないときは、`/research-report`と打って呼び出してください。

スクリプトだけを使うこともできます。

```bash
python3 skills/research-report/scripts/check_report.py report.md --texts sources/
node skills/research-report/scripts/render.mjs report.md report.html
```

## 原稿の書き方

`## 結論`と`## 出典`を必ず置き、事実の文の末尾に`〔1〕`の形で出典の番号を付けます。型は[references/report-template.md](skills/research-report/references/report-template.md)にあります。Markdownの要素とplain-uiの部品の対応は[references/components.md](skills/research-report/references/components.md)にあります。主なものは次のとおりです。

| Markdown | plain-uiの部品 |
| --- | --- |
| 表 | Table（数値の列は右寄せ） |
| `[文字](URL)` | TextLink（外部のサイトは新しいタブで開く） |
| `> [!NOTE]`、`> [!WARNING]`など | Banner |
| `> 原文："..."` | CardとBadge |
| `---` | Separator |
| `## 出典`の一覧 | WebSearchResultsの「見つけたページ」の並べ方 |

見本は、架空の調査の原稿（[tests/fixtures/report.md](tests/fixtures/report.md)）と、それをHTMLにしたもの（[docs/sample-report.html](docs/sample-report.html)）です。HTMLはダウンロードしてブラウザーで開いてください。

## plain-uiとの同期

`render.mjs`は、`renderer/`のコードを、plain-uiとReactごと1ファイルにまとめたものです。スキルを使うときはNode.jsで動かすだけで、npmのパッケージを入れなくて済みます。plain-uiの版を上げるときは、`renderer/`で作り直します。

```bash
cd renderer
npm install @knk1313/plain-ui@<版> --save-exact
npm run build
```

手順の詳しいことは[references/components.md](skills/research-report/references/components.md)にあります。

## 必要なもの

- Python 3.9以上（原稿の点検。標準ライブラリーだけで動きます）
- Node.js 18以上（HTMLへの変換）
- 校正に使う場合：docs-rules

## 構成

| パス | 内容 |
| --- | --- |
| `skills/research-report/SKILL.md` | 手順の本体 |
| `skills/research-report/references/` | レポートの型、調べ方、並列で集める手順、部品の対応 |
| `skills/research-report/scripts/render.mjs` | 原稿のMarkdownをHTMLにする。`renderer/`から作ったファイル |
| `skills/research-report/scripts/check_report.py` | 原稿を点検する |
| `skills/research-report/assets/` | HTMLのひな形と、`renderer/`から作ったCSS |
| `renderer/` | `render.mjs`のもとのコード（TypeScriptとReact）、ビルド、テスト |
| `tests/` | 原稿の点検のテストと、テストに使う架空の原稿 |
| `scripts/build-zip.sh` | アプリに上げるzipを作り、展開したスキルだけで動くかを確かめる |
| `docs/` | 見本のHTML |
| `ci/plugin-validate/` | CIでプラグインの設定を検証するときに使うClaude Codeの版 |

## 開発

```bash
python3 -m unittest discover -s tests
cd renderer && npm ci && npm run check:types && npm run lint && npm run build && npm test
```

## バージョン管理

[Semantic Versioning 2.0.0](https://semver.org/lang/ja/)に従い、`vX.Y.Z`の形のgitタグで版を示します。タグはgitだけに置き、`plugin.json`にはバージョンを書きません。

| 上げる桁 | 変更の内容 |
| --- | --- |
| X（メジャー） | 原稿の記法の削除や意味の変更、`render.mjs`や`check_report.py`の引数の変更、インストール方法の変更 |
| Y（マイナー） | 記法や部品の追加、plain-uiの版上げなど、既存の原稿がそのまま使える変更 |
| Z（パッチ） | 誤字や説明の修正、変換や点検の不具合の直し |

- `1.0.0`までは`0.Y.Z`で、マイナーの変更にも記法の削除や意味の変更を含めることがあります
- 変更点は[Releases](https://github.com/knk1313/research-report/releases)に書きます。リリースの手順は[AGENTS.md](AGENTS.md)の「リリース」を参照してください

## ライセンス

未定です。
