# Report format

Write the manuscript (`report.md`) in the following format. Always include `## 結論` and `## 出典`, and do not rename them (`check_report.py` and `render.mjs` identify them by name). Make 2 to 4 sections in between to fit the question.

Do not leave the guidance comments (`<!-- -->`) in the manuscript.

````markdown
# <問いを、答えが気になる形の一文で>

<リード文。何を、どの範囲で、何を使って調べたかを1〜2文で>

## 結論

- <問いへの答え。数値を一つ入れる>〔1〕
- <答えを支える、または限定する事実>〔2、3〕
- <読む人が次に決めることに効く事実>〔4〕

## <観点1：問いを分けた1つ目>

<!-- 結論の1項目目を支える事実。表か箇条書きを優先する -->

## <観点2>

## 分かっていないこと

<!-- 調べたが分からなかったこと、出典どうしで食い違うこと、範囲の外に置いたこと。なければ「調べた範囲では、ない」と書く -->

## 出典

1. [<ページや資料の題>](<URL>) — <発行者>、<発行日>（<参照した日>）
2. [<題>](<URL>) — <発行者>、<発行日>
````

## How to write

- Make conclusion items sentences with a matching subject and predicate. Do not end them on a noun (体言止め)
- In bullet lists, write one item per line with a half-width space after the mark or number (`- 項目`, `1. 手順`)
- Make every row of a numeric table column a number (`120,000人`, `1.4倍`, `35%`). Then it is right-aligned in HTML
- Number the source list in order of first use in the body. Do not list pages not used in the body
- When quoting a source, copy only the one sentence central to the claim, verbatim from the source text, as `> 原文："..."`. Up to 1 or 2 places per section
- Use `> [!WARNING]` for things to call attention to, and `> [!NOTE]` for premises and provisos. Up to 3 per report. With many, none of them stands out

## When handling many papers

When handling many papers, as in surveying prior work, put a table with one row per paper in a viewpoint section.

```markdown
| 論文 | 対象 | 方法 | 分かったこと |
| --- | --- | --- | --- |
| 佐藤ほか（2024）〔1〕 | 架空県の5市 | 住民の意見の自由記述を分類 | 交通の課題が最も多い |
```

For one that needs to be read deeply, make a separate report with the paper-analysis skill and link to it from this report.
