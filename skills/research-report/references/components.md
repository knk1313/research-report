# Markdownとplain-uiの部品の対応

`scripts/render.py` は、原稿のMarkdownを読み、要素ごとに `scripts/components.py` の関数を呼んでHTMLを組む。関数は、plain-ui（https://github.com/knk1313/plain-ui）のReactの部品が出す要素とクラスを写したものである。部品にない要素（見出し、段落、箇条書き）は、plain-uiの `docs/typography.md` と `docs/spacing/` の決まりに合わせる。

## 対応表

| Markdown | 描くもの | plain-uiの出どころ |
| --- | --- | --- |
| `# 見出し` | ページ見出し（`text-2xl font-semibold`）。1つだけ | `docs/typography.md` |
| `# ` の直後の段落 | リード文（`text-muted-foreground`） | `docs/typography.md` |
| `## 見出し` | 節の見出し（`text-xl font-semibold`）。節は `space-y-4`、節どうしは `space-y-8` | `docs/typography.md`、`docs/spacing/placement.md` |
| `### ` `#### ` | 小見出し（`text-lg font-medium`、`text-base font-medium`） | `docs/typography.md` |
| 段落 | 読ませる文章（`max-w-prose text-base leading-relaxed`） | `docs/typography.md` |
| `- ` `1. ` | 箇条書き（2段まで） | `docs/typography.md` |
| 表 | Table、TableHead、TableRow、TableHeaderCell、TableCell。すべての行が数値の列は右寄せ・等幅数字 | `components/table/Table.tsx` |
| `[文字](URL)`、裸のURL | TextLink。外部のサイトは `external`（新しいタブで開く印つき） | `components/text-link/TextLink.tsx` |
| `〔1〕` `〔1、3〕` | 出典の一覧へのTextLink | `components/text-link/TextLink.tsx` |
| `〔p.5 §3.2〕` | 根拠の場所（`text-sm text-muted-foreground`） | `docs/typography.md` |
| `> [!NOTE]` | Banner（`info`） | `components/banner/Banner.tsx` |
| `> [!TIP]` | Banner（`success`） | 同上 |
| `> [!IMPORTANT]` | Banner（`interactive`） | 同上 |
| `> [!WARNING]` | Banner（`warning`） | 同上 |
| `> [!CAUTION]` | Banner（`danger`。読み上げは `alert`） | 同上 |
| `> 補足：...` | Banner（`neutral`） | 同上 |
| `> 原文："..."` | Cardの中に、Badge「原文」と引用の文 | `components/card/Card.tsx`、`components/badge/Badge.tsx` |
| `> ` そのほかの引用 | Cardの中に、Badge「引用」と引用の文 | 同上 |
| `---` | Separator | `components/separator/Separator.tsx` |
| `` `コード` ``、コードブロック | `font-mono` の文字。ブロックはCardと同じ面 | `docs/typography.md` |
| `## 出典` の番号付きリスト | 出典の一覧。題を新しいタブで開くリンクにし、下にサイトの名前を書く | `components/web-search-results/WebSearchResults.tsx` の「見つけたページ」 |
| `## ` が4個以上 | 目次（Cardの中のリンクの一覧） | `components/card/Card.tsx` |

## 色と書体

- 色：`assets/tokens.css` に、plain-uiの `tokens/tokens.css` の色の変数（ライト、OSがダークのとき、`data-theme="dark"` で固定したとき）を写してある。`scripts/sync_plain_ui.py` が作るファイルで、手で直さない
- クラス：`assets/utilities.css` に、部品が使うTailwindのクラスだけを、Tailwind v4と同じ値で定義してある。色の値は書かず、`tokens.css` の変数だけを使う
- 書体：plain-uiはNoto Sans JPをnpmのパッケージで読み込むが、1ファイルのHTMLではGoogle Fontsから読み込む（`assets/page.html`）

## plain-uiが変わったとき

色が変わったとき：

```bash
git clone --depth 1 https://github.com/knk1313/plain-ui /tmp/plain-ui
python3 <スキルのディレクトリ>/scripts/sync_plain_ui.py /tmp/plain-ui
```

部品のクラスが変わったときは、`scripts/components.py` の関数を、出典に書いたファイルに合わせて直す。新しいクラスを使ったら、`assets/utilities.css` にも足す。`tests/test_scripts.py` が、HTMLに出たクラスのうち `utilities.css` に定義のないものを見つける。

## 部品を足すとき

1. plain-uiの部品のファイルを読み、出す要素とクラスを `components.py` の関数に写す。関数の説明に出典のパスを書く
2. 原稿でその部品を呼ぶ記法を決め、`render.py` に足す。記法はMarkdownとして読んでも意味が通るものにする（GitHubのアラート `> [!NOTE]` のように）
3. この対応表と、テストの原稿（`tests/fixtures/report.md`）に足す
