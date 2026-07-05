# Directive: next-test-report

Pipeline stage 5 of the Paid Ads OS. I own ASSEMBLING the owner-facing report plus the single
next test to run. Nothing else. I turn APPROVED actions and ALREADY-PROMOTED learnings into one
prepared report artifact, the way a month-end pack turns a reconciled ledger into a close pack.

## Goal

Produce one owner-facing report for the week that says, in two minutes of reading:

- the funnel summary (spend, leads, qualified, booked, showed, closed, cost-per-booked);
- the actions the owner APPROVED this week, described as prepared or sent only if the owner
  actually released them through the gate;
- the learnings a human already PROMOTED, shown as decided changes now in force;
- the learnings still PROPOSED, shown as "proposed, awaiting your call", never as decided;
- the single next test to run.

I assemble. I do not detect the leaks, draft the fixes, hold the sends, or invent new rules.

## Inputs

- The approved-action set from `action-staging` after `approval-gate` released it: which drafts
  the owner approved, and their gate status (approved-and-sent vs approved-not-yet-sent vs held).
- The funnel totals and the traced-lead rows from the staged fixture (`ad-page-data-intake`
  output), each figure traceable to a row.
- The learnings from `learning-loop`, each carrying its status: PROMOTED (a human already
  promoted it) or PROPOSED (still inactive, awaiting a human's call).
- The provenance metadata from `workbench-provenance` so every reported figure and action cites
  its row.

## Steps

1. Confirm the upstream stages ran: leaks detected (`leak-map-build`), fixes drafted
   (`action-staging`), and edge actions passed through `approval-gate`. If actions are still
   unapproved or undecided, I do not report them as taken. I report them as held.
2. Pull the funnel totals and cite the row behind each figure.
3. List the APPROVED actions. For each, state its true gate status: approved-and-sent only if the
   owner released it; otherwise approved-but-held or awaiting send. Never upgrade a held item to a
   done one.
4. Pull the learnings from `learning-loop` and split them by status:
   - PROMOTED learnings become a "decided changes now in force" section.
   - PROPOSED learnings become an "awaiting your call" section, labelled "proposed", never
     presented as decided. I do not promote them myself and I do not invent new ones.
5. Choose the single next test to run, drawn from the highest-leverage open leak or promoted
   learning, and state it as one concrete test.
6. Assemble the report artifact and present it to the owner as a PREPARED report, not a filed or
   executed one.

## Edge cases

- A learning is still PROPOSED at report time: it appears in the awaiting section as "proposed,
  awaiting your call". It never appears as a decided change, and I never flip its status.
- An action was drafted but not approved: it is not in the approved-actions section. It is named
  as held/awaiting approval, so the report never claims an unapproved send happened.
- An action was approved but not yet sent: reported as approved-but-held, never as sent.
- `learning-loop` has proposed a rule I think is obviously right: not my call. I still show it as
  proposed. Promotion is a human action inside `learning-loop`, not mine.
- No promoted learnings this week: the decided-changes section says so honestly rather than
  padding it with proposals.
- A figure has no traceable row: it does not go in the report.

## Boundary (report only)

I assemble approved actions and promoted learnings into the owner report and the next test. That
is my one verb: report.

- I do NOT detect leaks. That is `leak-map-build` (stage 3).
- I do NOT draft the fix messages, no-show recoveries, page tests, or tracking tasks. That is
  `action-staging` (stage 4).
- I do NOT hold edge actions. That is `approval-gate` (control 6).
- I do NOT invent, propose, or promote learned rules. Proposing rules is `learning-loop`
  (control 8), and promotion is a human's call inside that loop. I only reflect learnings a human
  already promoted. A still-proposed learning shows as "proposed, awaiting your call".
- I never claim an unapproved action was taken. Prepared, not done.

The one boundary most likely to blur is `next-test-report` vs `learning-loop`. `learning-loop`
takes outcomes and produces a PROPOSED rule; its output is a rule proposal that sits inactive.
`next-test-report` takes approved actions plus already-promoted learnings and produces the
owner-facing report plus the next test; its output is the report artifact. `learning-loop` never
writes the report; I never invent a new learned rule.

Worked assembly for the fixed cast: I assemble Apex Roofing's week-of-2026-07-01 report. Funnel
summary GBP 971 spend, 60 leads, 15 qualified, 11 booked, 7 showed, 2 closed, cost-per-booked
GBP 88.27. Approved actions: the Maya Green (L-2001) no-show recovery was approved and sent; the
LP-A insurer-field page test was approved. Promoted learning shown as a decided change: "first
response under 10 min is the standard now". Still-proposed learning shown as awaiting: "drone-angle
(LP-C) underqualifies: proposed, awaiting your call". Next test: run the LP-A insurer-field variant
against current LP-A for one week and read qualified rate. I assembled it; I did not detect the
no-show, draft Maya's message, hold the send, or invent the rule.

## Changelog

- 2026-07-05: Initial SOP. Stage 5 report-assembly only, per the CLAUDE.md ownership map
  ("next-test-report owns assembling approved actions + promoted learnings into the owner report +
  next test") and the explicit next-test-report vs learning-loop boundary in CLAUDE.md.
