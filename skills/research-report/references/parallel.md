# Plan and collect in parallel

Use this in step 2 when the question is broad. Make a plan first, then start workers (担当, subagents) in parallel to collect. Put the collected results in the same `notes.md` and `sources/` as when investigating in order, so nothing changes from step 3 on.

Starting workers uses many times more tokens than investigating in order. What the plan decides is not starting workers that do not affect the conclusion, and the limit per worker.

## Conditions for use

Use when both of the following apply.

- The question splits into three or more non-overlapping viewpoints (sub-questions)
- Investigating in order is not expected to fit within the limits (15 searches, 20 pages)

If either does not apply, investigate in order as in `research.md`. Also investigate in order in an environment with no tool for starting workers (the Agent tool and the like).

## 1. Decide the done state and the sub-questions

Below the question, reader, and scope written at the top of `notes.md` in step 1, write the following.

- Done state (完了の形): what the conclusion section must be able to say for the work to be finished. Tentatively write up to 3 conclusion items
- Sub-questions: 3 to 5. Attach to each one sentence on 「答えると結論の何が進むか」 (what answering it advances in the conclusion). Cut sub-questions you cannot answer this for in one sentence
- Depth: for a question about grasping a whole field, collect broadly and shallowly. For a question whose reader is deciding something, collect deeply the primary information bearing on the decision criteria

Review the listed sub-questions with the following three.

| Review | Question | How to fix |
| --- | --- | --- |
| Above | Is there an item in the tentative conclusion that no sub-question answers? | Add a sub-question, or fix the tentative conclusion |
| Across | Will two sub-questions end up reading the same pages? | Merge into one, or split by scope (period, region, information source) |
| Below | Is it decided what to look for to get an answer? | Add the kind of material to look for (statistics, official announcements, papers, and so on) |

## 2. Decide the number of workers and the limits

| Item | Rule |
| --- | --- |
| Number of workers | One per sub-question. 3 to 5 |
| Limit per worker | Up to 12 searches and page reads combined |
| Additional research | Up to once in total (done in 5) |
| Verifier (確かめ役) | Only for research where numbers drive the conclusion, one may be added |
| Model | Start all workers, including the additional research and the verifier, on Sonnet |

Start all workers on Sonnet. With the Agent tool, specify `model: "sonnet"`. Do the planning, manuscript, checking, and proofreading yourself, not through workers. When the user specifies a model, follow that.

For a question too large to fit within the limits, do not add workers. Propose to the user that the question be split.

## 3. Write the request text

A worker has not seen this conversation. Give each worker a request text that states the following six.

1. Purpose: the overall question, and what in the conclusion this sub-question affects
2. Scope: period, region, subject. State not to research what other workers cover
3. Information sources: copy the 「Search order」 of `research.md` and the handling of pages that cannot be opened (do not go around through copies, caches, or archives)
4. Limit and stopping point: the per-worker limit and what you want answered. State that on reaching the limit, the worker returns what was confirmed and the remaining gaps
5. Save location and numbers: the absolute path of `<作業フォルダー>/sources/` and the numbers to use. Separate the hundreds digit per worker, such as from 101 for worker 1 and from 201 for worker 2
6. Return format: the items in the form of 「Research notes」 in `research.md`, listed in number order, with 「残った穴」 (remaining gaps) as a bullet list at the end. Do not return page bodies

Do not let workers write to `notes.md`. Have them save only the body of pages whose original text is quoted, to `sources/<番号>.txt`.

## 4. Collect in parallel

Start all workers at once.

- Add the returned items to `notes.md` in worker order. Put a heading `## 担当2：<サブ質問>` for each worker and list the items under it
- Treat the key points and original text a worker returned as claims written by the worker. Compare the numbers used in the manuscript with the source texts in step 4
- When most workers have finished and only one is slow, cut that one off and move on. Treat the cut-off sub-question as a gap in 5

## 5. Check the gaps

In light of the tentative conclusion, list the points where the answer is lacking.

- Do additional research only once. Investigate in order yourself, or start just one worker. The limit is that of one worker
- Write points the additional research does not fill in 「分かっていないこと」 of the manuscript
- When numbers or claims disagree between workers, keep both, per the rule in `research.md`

When done, proceed to step 3 (write the manuscript).
