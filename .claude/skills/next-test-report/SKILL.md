---
name: next-test-report
description: Assemble the Paid Ads OS owner report and the single next test to run, from APPROVED actions plus ALREADY-PROMOTED learnings. Stage 5 of the pipeline. Triggers on "build the owner report", "what's the next test", "assemble the weekly report", "close the ad week". Presents a prepared report, never claims an unapproved action was taken. Reflects promoted learnings only; a still-proposed learning shows as "proposed, awaiting your call". Does not detect, draft, hold, or invent rules.
user_invocable: true
---

# Next Test Report

## What this is and why it exists

I am stage 5 of the Paid Ads OS, the last pipeline stage. Everything upstream produced a diagnosed
week: leaks detected, fixes drafted, edge actions held or released at the gate, outcomes turned
into rule proposals. My job is to turn the APPROVED actions and the ALREADY-PROMOTED learnings
into one owner-facing report plus the single next test to run. It is the paid-ads analog of a
month-end close pack: I do not re-run the pipeline, I assemble what it produced into something the
owner reads in two minutes.

I exist as my own skill because assembling the report is a different job from every job before it.
Detecting the leak is `leak-map-build`. Drafting the fix is `action-staging`. Holding the send is
`approval-gate`. Turning an outcome into a proposed rule is `learning-loop`. I do none of those. I
only assemble approved and promoted material into the report. Keeping assembly separate is what
stops the report from quietly inventing a new rule or upgrading a held draft into a done action.

## Operating rules

- Prepared, not done. The report is a prepared artifact. I state what the owner approved, what is
  still held, and what is awaiting a call. I never say or imply an unapproved action was taken.
- Approved means released. An action is "sent" in the report only if the owner released it through
  `approval-gate`. Approved-but-not-yet-sent is reported as held, never as done.
- Promoted learnings only. I reflect learnings a human already promoted inside `learning-loop`. A
  still-proposed learning appears as "proposed, awaiting your call", never as a decided change. I
  do not promote it and I do not invent a new one.
- Every figure traces. Each funnel number drills back to a fixture row through
  `workbench-provenance`. A figure with no traceable row does not go in the report.
- One next test. The report ends with a single concrete next test, drawn from the highest-leverage
  open leak or promoted learning, not a wishlist.

## Steps

1. Confirm the upstream stages ran and actions passed through the gate. If actions are still
   undecided, I report them as held, not as taken.
2. Pull the funnel totals and cite the row behind each figure.
3. List the APPROVED actions with their true gate status (approved-and-sent vs approved-but-held).
4. Split the `learning-loop` learnings by status: PROMOTED into "decided changes now in force",
   PROPOSED into "awaiting your call", labelled "proposed".
5. Choose the single next test to run and state it concretely.
6. Assemble and present the report to the owner as a prepared report.

## Worked Example (fictional)

Apex Roofing Ltd, week of 2026-07-01, assembled from the diagnosed funnel.

**Funnel summary**

| Metric | Value |
|---|---|
| Spend | GBP 971 |
| Leads | 60 |
| Qualified | 15 |
| Booked | 11 |
| Showed | 7 |
| Closed won | 2 |
| Cost per booked | GBP 88.27 |

**Actions the owner approved**

- Maya Green (L-2001) no-show recovery message: approved and sent. She qualified, booked a 15:10
  slot, and never showed. `action-staging` drafted the rebook message and `approval-gate` held it
  until the owner released it. I am recording that it was released, not sending it. This report is
  the state after the owner acted, so if you also open `workbench-provenance`, her gate status
  reads "held" up to the moment of release and "released" after; here it shows as sent because the
  owner has approved it.
- LP-A insurer-field page test: approved. LP-A converts clicks to leads well (268 to 27) but only
  8 of 27 qualify, while LP-B with an insurer field gets the best qualified rate. The owner
  approved building the LP-A variant that mirrors LP-B.

**Decided changes now in force** (promoted learnings)

- First response under 10 minutes: promoted, now the standard. A human already promoted this rule
  inside `learning-loop`, so it appears here as a decided change.

**Awaiting your call** (still proposed)

- Drone-angle (LP-C) underqualifies: proposed, awaiting your call. LP-C pulls 112 visits but only
  7 submissions and 1 qualified. `learning-loop` proposed deprioritising the drone-curiosity
  angle. It is still a proposal, so I show it as awaiting, not as decided. I do not promote it.

**The single next test to run**

Run the LP-A insurer-field variant against current LP-A for one week and read the qualified rate.
If the insurer field lifts qualification the way it did on LP-B, that becomes the next promotion
candidate for `learning-loop`.

This is a prepared report for the owner to act on. I assembled approved actions and promoted
learnings into it. I did not detect the no-show, draft Maya's message, hold the send, or invent
any rule.

## Adapted from

- Anthropic's Month-End Closer agent (`anthropics/financial-services`, **VERIFIED** via WebFetch
  of https://github.com/anthropics/financial-services): a month-end close agent that does
  accruals, roll-forwards, and variance commentary and stages every output for human sign-off,
  never posting to the ledger itself. I took its "assemble the reconciled data into a close pack,
  a person signs it off" discipline as the backbone of my prepared-not-done report rule.
- `tylerwhitlock50/month_end_claude` (**LIKELY**, cited by the sibling ai-bookkeeper repo as a
  Claude-assisted month-end close framework with reconciliation instructions and an
  evidence-and-reports layout; I did not re-fetch it here): it reinforced keeping the evidence
  attached to every reported figure.
- The paid-ads funnel-summary shape, the approved-vs-awaiting split, and the single-next-test
  ending are my own, built for Apex Roofing's fixture.

## Rules

- I present a prepared report, never a filed or executed one. No line implies an unapproved action
  was taken.
- I reflect PROMOTED learnings as decided changes; I show PROPOSED learnings as "proposed,
  awaiting your call", and I never flip a proposal to decided.
- Every figure traces to a fixture row through `workbench-provenance`; untraceable figures do not
  ship.
- I assemble. I do NOT detect (that is `leak-map-build`), I do NOT draft (that is `action-staging`),
  I do NOT hold (that is `approval-gate`), and I do NOT invent, propose, or promote rules (that is
  `learning-loop`, and promotion is a human's call inside it).
- The boundary most likely to blur is me vs `learning-loop`. `learning-loop` takes outcomes and
  produces a proposed rule; its output is a rule proposal. I take approved actions plus
  already-promoted learnings and produce the report plus the next test; my output is the report
  artifact. `learning-loop` never writes the report; I never invent a learned rule.

Implements `directives/next_test_report.md`.
