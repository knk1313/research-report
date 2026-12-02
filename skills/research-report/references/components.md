# Markdownとplain-uiの部品の対応

`scripts/render.mjs` は、原稿のMarkdownを読み、要素ごとにplain-ui（`@knk1313/plain-ui`、https://github.com/knk1313/plain-ui）のReactの部品を置いて、HTMLを組む。部品にない要素（見出し、段落、箇条書き、コード）は、plain-uiの `docs/typography.md` と `docs/spacing/` の決まりのクラスで描く。

`render.mjs` は、リポジトリの `renderer/` のコード（TypeScript）を、plain-uiとReactごと1ファイルにまとめたものである。スキルを使うときはNode.jsで動かすだけで、npmのパッケージを入れなくてよい。

## 対応表

| Markdown | 描くもの | plain-uiの部品、決まり |
| --- | --- | --- |
| `# 見出し` | ページ見出し（`text-2xl font-semibold`）。1つだけ | `docs/typography.md` |
| `# ` の直後の段落 | リード文（`text-muted-foreground`） | `docs/typography.md` |
| `## 見出し` | 節の見出し（`text-xl font-semibold`）。節は `space-y-4`、節どうしは `space-y-8` | `docs/typography.md`、`docs/spacing/placement.md` |
| `### ` `#### ` | 小見出し（`text-lg font-medium`、`text-base font-medium`） | `docs/typography.md` |
| 段落 | 読ませる文章（`max-w-prose text-base leading-relaxed`） | `docs/typography.md` |
| `- ` `1. ` | 箇条書き（2段まで） | `docs/typography.md` |
| 表 | 表。すべての行が数値の列は右寄せ・等幅数字。はみ出す表は横に送る | `Table`、`TableHead`、`TableBody`、`TableRow`、`TableHeaderCell`、`TableCell` |
| `[文字](URL)`、裸のURL | TextLink。外部のサイトは `external`（新しいタブで開く印つき） | `TextLink` |
| `〔1〕` `〔1、3〕` | 出典の一覧へのTextLink | `TextLink` |
| `〔p.5 §3.2〕` | 根拠の場所（`text-sm text-muted-foreground`） | `docs/typography.md` |
| `> [!NOTE]` | Banner（`info`） | `Banner` |
| `> [!TIP]` | Banner（`success`） | 同上 |
| `> [!IMPORTANT]` | Banner（`interactive`） | 同上 |
| `> [!WARNING]` | Banner（`warning`） | 同上 |
| `> [!CAUTION]` | Banner（`danger`。読み上げは `alert`） | 同上 |
| `> 補足：...` | Banner（`neutral`） | 同上 |
| `> 原文："..."` | Cardの中に、Badge「原文」と引用の文 | `Card`、`Badge` |
| `> ` そのほかの引用 | Cardの中に、Badge「引用」と引用の文 | 同上 |
| `---` | Separator | `Separator` |
| `` `コード` ``、コードブロック | `font-mono` の文字。ブロックはCardと同じ面 | `docs/typography.md` |
| `## 出典` の番号付きリスト | 出典の一覧。題を新しいタブで開くリンクにし、下にサイトの名前を書く | `TextLink`。並べ方は `WebSearchResults` の「見つけたページ」にそろえる（部品のままでは、たたんで表示され、本文から飛べないため） |
| `## ` が4個以上 | 目次（Cardの中のリンクの一覧） | `Card` |

## 色と書体

- 色とクラス：`assets/report.css` は、`renderer/` のビルドが、Tailwind CSS v4とplain-uiの `tokens.css` から作る。使う部品と `renderer/src/` に出てくるクラスだけを含む。手で直さない
- 書体：plain-uiはNoto Sans JPをnpmのパッケージで読み込むが、1ファイルのHTMLでは書体のファイルを置けないので、Google Fontsから読み込む（`assets/page.html`）。そのため、ビルドでは `tokens.css` から書体のパッケージの読み込みを除く

## plain-uiが変わったとき

リポジトリの `renderer/` で、plain-uiの版を上げて作り直す。Dependabotが版上げのPRを出したときも同じで、PRのブランチで作り直して差分をコミットする。

```bash
cd renderer
npm install @knk1313/plain-ui@<版> --save-exact
npm run build   # skills/research-report/scripts/render.mjs と assets/report.css を作り直す
npm test
```

CIは、コミットした `render.mjs` と `report.css` が、いまのコードと依存パッケージから作ったものと同じかを確かめる（`npm run check:build`）。

## 部品を足すとき

1. 使う部品を `renderer/src/Report.tsx` で読み込んで置く。新しい部品を使ったら、`renderer/src/report.css` の `@source` に、その部品のディレクトリを足す（足さないと、部品のクラスのCSSが出ない）
2. 原稿でその部品を呼ぶ記法を決め、`renderer/src/parse.ts` に足す。記法はMarkdownとして読んでも意味が通るものにする（GitHubのアラート `> [!NOTE]` のように）
3. この対応表と、テストの原稿（`tests/fixtures/report.md`）と、`renderer/test/` に足す。テストは、HTMLに出たクラスのうちCSSに定義のないものを見つける
