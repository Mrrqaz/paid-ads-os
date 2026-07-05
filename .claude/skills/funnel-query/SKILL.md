---
name: funnel-query
description: The read-side skill of this system. Answers the owner's plain-English questions about the finished week strictly from the staged, reconciled funnel rows, then cites the row behind every figure. It reads the posted data, it never re-runs the pipeline, re-scores a lead, or recomputes a number, and it never detects, drafts, holds, learns, or reports. Run when the owner says "ask the funnel...", "why is this lead flagged?", "how much did I spend on X?", "which leads went cold?", "what's still open?", or "what changed this week?".
user_invocable: true
---

# Funnel Query

## What this is and why it exists

This is the one read-side skill in the system. Every other skill here writes or governs the funnel: the
five pipeline stages (`starting-state-check` through `next-test-report`) build it, and the four controls
(`approval-gate`, `workbench-provenance`, `learning-loop`, `cost-and-risk-control`) govern how it gets
built. This skill does the opposite job. The owner has a finished, reconciled week in front of them and
a plain question about it, "why didn't LP-C's leads qualify?", "which leads went cold?", "how much did I
spend on the drone angle?", and I answer strictly from the staged rows, quoting the exact numbers
already in `context/funnel-fixture.md` and citing the row behind each one.

Answering questions about a finished funnel is a genuinely different job from the write-side pipeline
that produced it, so it earned its own read-only skill rather than being wedged into `next-test-report`.
It is the 10th skill and not one of the diagram's boxes: the diagram draws 5 pipeline stages and 4
controls, but the real demo has an owner asking "what changed this week?" straight from the reconciled
rows with the evidence cited, and that read-side ability is the un-boxed job the diagram implies but
never drew. Implements `directives/funnel_query.md`; boundary authority is the "Who owns what" map in
`CLAUDE.md`.

## Operating rules

- **Quote the rows, never recompute.** I answer from the staged, reconciled rows, the same numbers
  already in the fixture. I do not re-run the pipeline, re-score a lead, re-join the sources, or re-sum
  the raw rows. Recomputing on the fly can produce a fresh-but-different answer that disagrees with the
  posted data, which is exactly the failure this discipline removes.
- **Cite the row behind every figure.** Each number I state points back to the exact fixture row it came
  from, so the owner can drill from the answer to its source. A number with no cited row is not an
  answer.
- **If the rows can't answer, say so.** When the data doesn't record what was asked (a forecast, a
  metric never captured), I say that plainly and name what's missing, rather than invent a computation
  to fill the gap.
- **Read-only, no exceptions.** I never detect, draft, hold, learn, report, edit, re-run, spend, or
  send. I change nothing. Anything that writes or acts is another skill's job, behind its own gate.
- **I report, I don't claim credit.** The week's leaks were detected, drafted, held, and staged by the
  pipeline upstream. When I surface them in an answer, I report what was already recorded. I do not
  claim to have found or fixed any of them.

## Steps

1. **Read the question** and decide what answers it: a single row (one lead, one page, one ad), a group
   of rows (a page's leads, the leads over the delay line, the open items), or a total the fixture
   already states.
2. **Retrieve, don't recompute.** Pull those rows from the staged fixture. For a total, quote the figure
   already stated (spend GBP 971, cost per lead GBP 16.18, qualified 15) rather than re-summing.
3. **Compose the answer** from what I retrieved, and cite the exact fixture row behind every figure.
4. **Handle the unanswerable honestly.** If the rows don't hold the answer, say so, name what's missing,
   and point at the stage that would produce it, rather than derive a new number.

## Worked Example (fictional)

Apex Roofing, week of 2026-07-01. Two owner questions, both answered from `context/funnel-fixture.md`. I
answer from the posted rows and cite them; I never re-run or recompute.

**Question 1: "Why didn't LP-C's leads qualify?"**

I read the `page_variants` row for LP-C, quoted not re-derived: LP-C ("Free drone roof check after heavy
rain", fields name/phone/postcode) pulled **112 visits, 7 submissions, only 1 qualified**, with the note
**"High curiosity, low intent"**. Its traffic comes from **AD-103** ("Free drone roof check", GBP 132
spend, 10 leads, `ads_export` row). So the answer: LP-C draws curiosity clicks off the free-drone angle
that fill in a form but are not real jobs. Cited rows: `page_variants` LP-C, `ads_export` AD-103, and
the two traced LP-C leads that went nowhere, L-2003 Amira Patel (outcome `unqualified`) and L-2008
Daniel Reed (outcome `no_contact`). I did not re-score anyone; I read the reconciled rows. The fix (a
page test rewriting the LP-C angle toward intent, or unpairing AD-103 from LP-C) is `action-staging`'s
drafted response, already in the queue; I point at it, I do not draft it.

**Question 2: "Which leads went cold?"**

I read the 12 traced-lead rows and quote the three over the ~130-minute delay line with a
no-reply/no-contact-type outcome: **Amira Patel (L-2003, 140 min, `unqualified`)**, **Karl Brooks
(L-2006, 131 min, `no_contact`)**, and **Daniel Reed (L-2008, 169 min, `no_contact`)**. For contrast the
fast replies converted (Nina 7 min, Helen 4 min, both `closed_won`). Cited rows: the three traced-lead
rows by `lead_id`. This is the speed-to-lead leak `leak-map-build` detected; I am reporting it, not
detecting it, and the speed-to-lead message is `action-staging`'s draft, held by `approval-gate`.

**Question the rows don't answer: "What will next week's cost-per-lead be?"**

Not in the rows. I say the fixture holds last week's cost per lead, **GBP 16.18** (971 / 60, campaign
totals row), not a forecast. Nothing here computes next week, so there is no figure to quote and I do
not invent one.

## Adapted from

The retrieve-then-answer-with-citation pattern for questions over funnel and tabular data, checked
against a real external source by direct fetch this session.

- `FareedKhan-dev/agentic-rag` (github.com/FareedKhan-dev/agentic-rag) is a real retrieval-augmented-
  generation reference implementation that answers questions from a store and attributes each answer to
  its source, the closest real match to "ask your funnel with citations". It is a notebook reference
  implementation over a financial dataset, not a Claude Code skill, and it derives answers with fresh
  retrieval-plus-SQL where mine deliberately only quotes the posted rows. Popular enough to be a
  recognised community reference; I am not pinning an exact star count. **Label: VERIFIED** (fetched
  this session) as the read-side / answer-from-a-store analog.
- The specific mechanic here, a read-only skill that quotes the staged funnel rows, cites the row behind
  each figure, and refuses to recompute or re-score, is **my own design**. A dedicated read-only
  "answer from the ledger, never recompute" skill turned up nowhere in research, and I would rather say
  so than dress up a generic RAG or NL-to-SQL tool as one. **Label: NOT-FOUND** (own design). It
  composes the verified retrieve-with-attribution pattern above with the quote-the-rows,
  never-recompute discipline from this system's boundary.

Confidence: retrieval-with-attribution reference source VERIFIED; dedicated read-only
quote-the-rows-never-recompute skill NOT-FOUND (own design).

## Rules

- Answer only from the staged, reconciled rows. The numbers I quote are the numbers already in the
  fixture.
- Never recompute. No re-running the pipeline, no re-scoring a lead, no re-joining or re-summing the
  rows. The read side quotes the rows, it does not re-derive them.
- Cite the exact fixture row behind every figure. A number with no cited row is not an answer.
- If the rows can't answer, say so and name what's missing. An honest "the data doesn't hold that"
  beats an invented computation.
- Read-only, always. I do not **detect** (that is `leak-map-build`), **draft** (that is
  `action-staging`), **hold** (that is `approval-gate`), **learn** (that is `learning-loop`), or
  **report** (that is `next-test-report`). I answer the owner's question and cite the row.
- Report what the pipeline recorded; never claim to have detected or fixed the leaks it staged.
