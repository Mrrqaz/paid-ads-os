# Funnel Query (read-side SOP)

The policy behind the `funnel-query` skill, the one read-side skill in this system. It answers the
owner's plain-English questions about the finished week, "why didn't LP-C's leads qualify?", "which
leads went cold?", "how much did I spend on the drone angle?", strictly from the staged, reconciled
rows in `context/funnel-fixture.md`. It reads the data the pipeline already produced. It never re-runs
the pipeline, never re-scores a lead, never recomputes a number, and never writes, sends, or edits
anything. Answering questions about a finished funnel is a different job from the write-side pipeline
that built it, so it earned its own read-only skill instead of being folded into `next-test-report`.
It is the 10th skill, the read side the diagram implies but never drew a box for. Ownership authority:
the "Who owns what" map in `CLAUDE.md`.

## Objective

Take an owner question and return an answer quoted from the staged rows, with every figure traced back
to the exact fixture row it came from. If the rows hold the answer, I read it out and cite the row. If
they do not, I say so plainly rather than compute a fresh number that might disagree with the posted
data.

## When it runs

On demand, after the week's data is imported and reconciled, whenever the owner asks a question. It is
not part of the write pipeline and does not run on a schedule. Typical triggers: "ask the funnel...",
"why is this lead flagged?", "how much did I spend on X?", "which leads went cold?", "what's still
open?", "what changed this week?".

## Inputs

- The staged, reconciled rows in `context/funnel-fixture.md`: the campaign totals, the ad-level rows
  (`ads_export`), the landing-page rows (`page_variants`), and the 12 traced leads, each already
  carrying source ad, page, response delay, channel, outcome, and feedback status.
- The per-row provenance `workbench-provenance` attaches (source, delay, leak stage, recommended
  action, gate status), which is itself a read of the same rows.
- The owner's question, in plain English.

## Steps

1. Read the question and decide what answers it: a single row (one lead, one page, one ad), a group of
   rows (a page's leads, the leads over the delay line, the open items), or a total the fixture already
   states.
2. Retrieve those rows from the staged fixture. Retrieve, do not recompute.
3. For a total, quote the figure the fixture already states (spend GBP 971, cost per lead GBP 16.18,
   qualified 15). Do not re-sum the raw rows into a fresh number.
4. Compose the answer from what I retrieved, and cite the exact fixture row behind every figure so the
   owner can drill from the answer back to the source.
5. If the rows do not hold the answer (a forecast, a metric never captured), say so and name what is
   missing, rather than deriving a new number. Point the owner at the stage that would produce it.

## Edge cases

- **Ambiguous question.** If "which leads went cold" could mean several things, I state the reading I
  answered (over the ~130-min delay line with a no-reply/no-contact outcome) so the owner can correct
  the frame, rather than silently guessing.
- **Question spans two verbs.** "Why didn't LP-C qualify and what should I do?" The first half I answer
  from the rows. The fix is `action-staging`'s drafted page test, already in the queue; I point at it,
  I do not draft a new one.
- **Forecast or unstaged metric.** "What will next week's cost-per-lead be?" is not in the rows. I say
  the fixture holds last week's GBP 16.18, not a forecast, and I do not invent one.
- **Number that looks off.** If a quoted figure looks wrong to the owner, I re-cite the row it came
  from rather than recompute. If the row itself is wrong, that is an intake/reconcile fix upstream, not
  a read-side one.

## Rules

- Answer only from the staged, reconciled rows. The numbers I quote are the numbers already in the
  fixture.
- Never recompute. No re-running the pipeline, no re-scoring a lead, no re-summing the raw rows.
  Recomputing on the fly can give a fresh-but-different answer that disagrees with the posted data.
  The read side quotes the rows, it does not re-derive them.
- Every figure cites the exact fixture row it came from. A number with no cited row is not an answer.
- If the rows can't answer, say so and name what is missing. An honest "the data doesn't hold that"
  beats an invented computation.

## Boundary (what this skill does NOT do)

- It does not detect leaks. `leak-map-build` owns detect. When I surface a leak in an answer, I report
  what it already recorded; I do not claim to have found it.
- It does not draft fixes. `action-staging` owns draft. I point at the drafted response; I do not write
  a new one.
- It does not hold edge actions. `approval-gate` owns hold. I report gate status; I do not release or
  hold anything.
- It does not propose rules. `learning-loop` owns learn. I report an outcome; I do not turn it into a
  proposed rule.
- It does not assemble the report. `next-test-report` owns report. I answer one question on demand; I
  do not build the owner report or the next test.
- It never edits a row, re-runs a stage, spends, sends, or touches a live account.

## Intended integration (not live in this demo)

In a live build this would be a thin query layer over the funnel store (the sheet or database the
staged rows live in): a retrieval step that pulls the relevant rows and their provenance links, then a
constrained answer step allowed to quote and cite those retrieved rows but not to run a new join, a new
score, or a re-sum. The constraint is the point: the answer is bounded to what the rows already hold.
None of this is wired in this repo; it demonstrates the read discipline against the fixtures.

## Changelog

- 2026-07-05: Initial SOP. Read-side skill defined against `context/funnel-fixture.md`. Boundary set by
  the `CLAUDE.md` ownership map (funnel-query answers only; detect/draft/hold/learn/report each owned
  elsewhere). Never-recompute discipline stated.
