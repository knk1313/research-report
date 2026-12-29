---
name: research-report
description: あるテーマや問いについて、ウェブや資料を調べて根拠つきの日本語のレポート（HTMLのArtifact）にまとめる。「〇〇について調べてまとめて」「〇〇の現状をレポートにして」「〇〇と〇〇を比べて」「先行研究や事例を洗い出して」「〇〇の市場や制度を調べて」と頼まれたときに使う。AIは調べてMarkdownの原稿を書くところまでを行い、HTMLはスクリプトがplain-uiの部品で組む。観点が多い広い問いは、計画を立てて担当を並列に立てて集める。論文1本の中身を読み解く依頼はpaper-analysisを、資料に残さずチャットで答えれば足りる質問はquick-researchを使う。
---

# research-report

Settle on one question, investigate it, and summarize with sources only as much as the reader can use to make a judgment. The value of a report is not how much was researched but that the conclusion and its grounds can be checked right away.

Write the report and the final reply in Japanese.

The AI writes only as far as the Markdown manuscript. `scripts/render.mjs` builds the HTML from the React components of plain-ui (https://github.com/knk1313/plain-ui). Reading the design rules and how to build components anew for every report would use tokens and make the appearance vary each time.

## Overall flow

1. Decide the question and the reader
2. Investigate and make research notes
3. Write the manuscript (Markdown) using only the research notes as material
4. Check the manuscript (script)
5. Proofread the Japanese (if docs-rules is available, with a cap)
6. Turn it into HTML and publish (script)

Keep working files together: create `research-<短い名前>/` (<短い名前> = a short name) in the working location (inside the scratchpad if there is one). Put the saved source texts in `sources/` under it.

## 1. Decide the question and the reader

Do not start researching the wording of the request as is. First decide the following three in one sentence each, and write them at the top of `<作業フォルダー>/notes.md` (<作業フォルダー> = the working folder).

- Question (問い): the question the report's conclusion answers. Not 「〇〇について」 but the form 「〇〇は△△か」 or 「〇〇のうち、どれが□□に向くか」
- Reader and use (読む人と使い道): who reads it to decide what. Form a hypothesis from the wording of the request (for example, 「先行研究を洗い出して」 is for deciding how to position one's own research)
- Scope (範囲): period, region, subject. Do not research outside the scope

Only when you are not confident in the hypothesis, confirm it with the user in one line. When you cannot confirm, write the hypothesis in the lead sentence at the top of the report and proceed.

## 2. Investigate

First, decide how to collect.

- Investigate in order: when investigating one question in order is expected to fit within the limits below. Use this for most questions
- Plan and collect in parallel: when the question splits into three or more non-overlapping viewpoints and investigating in order is not expected to fit within the limits. Start 3 to 5 workers (担当, subagents) in parallel. How to plan, the request text, and how to assign source numbers are in `references/parallel.md`. In an environment with no tool for starting workers, investigate in order

With either way of collecting, give the research notes (`notes.md`) and the source texts (`sources/`) the same form. From step 3 on they are the same.

How to investigate and how to write the research notes are in `references/research.md`. Only the key points are written here.

- Look for primary information (public institutions, the parties involved, papers, official material) first, and use summary articles as guides to primary information
- For each page read, write the title, URL, publisher, date, key points, and excerpts of the original text in the research notes. For pages whose original text you quote, save the body to `sources/<番号>.txt` (<番号> = number)
- The default limits when investigating in order are 15 searches and 20 pages read. When a limit is reached, move the missing points to 「分かっていないこと」. Widen only when the user asked for 「しっかり」「網羅的に」. The limits when collecting in parallel follow `references/parallel.md`

## 3. Write the manuscript

Write `<作業フォルダー>/report.md` in the format of `references/report-template.md`.

- Write the conclusion in the first section. Up to 3 items in the conclusion. The reader must be able to judge from this section alone
- At the end of each sentence stating a fact, attach the source number in the form `〔1〕` or `〔1、3〕`. The numbers follow the order of the `## 出典` list
- Reduce information. Do not write facts that do not support the conclusion, even if correct. Aim for 4000 characters for the body (excluding the source list)
- Put comparisons in tables, and procedures and breakdowns in bullet lists. Do not write the same thing twice, in prose and in a table
- Distinguish what a source says (「市は〜としている」) from confirmed facts (「表では〜」). When writing a guess, write 「推測：」 and attach the grounds

The notation you can use, and which plain-ui component each becomes, are in `references/components.md`. Do not use notation that is not in the mapping table (HTML tags, footnotes, and so on).

## 4. Check the manuscript

```bash
python3 <スキルのディレクトリ>/scripts/check_report.py <作業フォルダー>/report.md --texts <作業フォルダー>/sources
```

`<スキルのディレクトリ>` (the skill directory) is the absolute path of the directory containing this SKILL.md. The script checks that the sections are all there, that `〔3〕` is in the source list, that source numbers are written in a form the HTML can link, that `原文："..."` is found in the saved text, and the body length. It exits with code 1 on errors, so fix the manuscript and rerun until it passes. For warnings, look at the content and decide whether to fix.

The script cannot verify numbers. Compare the numbers in the manuscript one by one against the research notes and the source texts.

## 5. Proofread the Japanese

If the docs-rules skill (https://github.com/knk1313/docs-rules) is installed, run its mechanical scoring (`evaluators/score.mjs`) only once, and fix the reported violations, up to 30, only once. Do AI evaluation only when the user asked for 「しっかり校正して」. If docs-rules is not installed, skip proofreading and write that in the final report.

Do not fix the finding on 「—」 (NOT-038) in the `## 出典` list, and do not count it toward the 30. It appears once per source, but the 「—」 is part of the report format: with 「、」 instead, the HTML shows 「、<発行者>」 under each title.

In proofreading, do not change facts, numbers, source numbers, or the contents of `原文："..."`. After proofreading, run the check in step 4 once more.

## 6. Turn it into HTML and publish

```bash
node <スキルのディレクトリ>/scripts/render.mjs <作業フォルダー>/report.md <作業フォルダー>/report.html
```

Runs on Node.js 18 or later. No npm packages need to be installed (plain-ui and React are inside `render.mjs`). It produces a single HTML file with no external files, containing plain-ui's color variables (light and dark) and the CSS of the classes the components use.

If Node.js is missing and it cannot run, do not write HTML by hand; write that fact and the path of `report.md` in the final report.

- Environment with the Artifact tool: publish `report.html` as an Artifact and show the link. Set `icon` to `search`
- Otherwise: show the path of the HTML file

Do not edit the HTML by hand. To change something, edit `report.md` and rebuild. To change the appearance, fix not the report but md-renderer, the origin of `render.mjs` (or plain-ui).

## Final report

In chat, do not repeat the contents of the report; write only the following, briefly.

```text
レポート：<ArtifactのリンクかHTMLのパス>
問い：<1で決めた問い>
結論：<結論を一文で>
集め方：並列（担当4本、追加の調査1回）
点検：出典 8件、原文の引用 3件すべて一致、誤り 0件
校正：機械の採点で違反12件 → 書き直し1回（AIによる評価は行っていない）
```

If there is something you could not fully investigate (a page could not be read, cut off at a limit, and so on), write it here.
