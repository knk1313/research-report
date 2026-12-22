# How to investigate

## Search order

1. Primary information: statistics and plans of public institutions, official material of the parties involved (companies, organizations, local governments), papers
2. Compilations of primary information: news reports, industry association reports, explanatory articles
3. Personal articles and social media: use only as guides to primary information; do not use as sources

Do not write from search result excerpts (snippets) alone. Read the page itself before writing it in the research notes.

When a page cannot be opened (does not load, is refused), look for other primary information with the same content. Do not go around through copies, caches, or archives. Write 「開けなかった」 for the page that could not be opened in the research notes, and report it in the final report.

## Limits

| Item | Default |
| --- | --- |
| Searches | 15 |
| Pages read | 20 |
| Sources listed in the report | Up to 12 |

These limits are for investigating in order. The limits when collecting in parallel follow `parallel.md`. The limit on sources listed in the report is the same for both.

When a limit is reached, write the missing points in 「分かっていないこと」 and proceed to the manuscript. When the user asked for 「しっかり」「網羅的に」, widen the limits up to 2 times. When the question splits into three or more non-overlapping viewpoints and is not expected to fit within the limits above, decide before starting to investigate to collect in parallel by the procedure in `parallel.md` (step 2 of SKILL.md). For a question so large that even parallel collection is not enough, propose to the user that the question be split.

## Research notes

Write each page read in `<作業フォルダー>/notes.md` in the following form. Write the manuscript using only these notes as material. Writing the manuscript while reading makes it easy for things filled in from memory to get mixed in.

```text
## 3. 運転手不足、増便に壁
- URL：https://news.example.com/2026/11/bus
- 発行者・日付：さくら新報、2026年11月20日（2026年12月1日に参照）
- 要点：市の担当者が、運転手の不足で増便できないと話した。運転手の数は書かれていない
- 原文："運転手が足りず、増便の要望に応えられていない"
- 本文：sources/3.txt
```

- Numbers are sequential within the research notes. Reassign the source numbers of the manuscript when writing the manuscript
- Copy 原文 (the original text) verbatim from the page. `check_report.py` later matches it against the text in `sources/`
- Saving the body is needed only for pages whose original text is quoted. To save, turn the page body into text and write it to `sources/<調査メモの番号>.txt` (the research note number)
- When numbers or claims disagree between sources, keep both in the notes and write them in 「分かっていないこと」 of the manuscript with both sources. Do not decide by guessing which is correct
