---
name: learning-loop
description: >-
  Turns realized paid-ads outcomes (booked, showed, closed_won, no_show, response
  times) into a PROPOSED reusable rule that stays inactive until a human promotes it.
  Use when asked "what has this learned", "propose a rule from the outcomes", "did that
  pattern hold", "promote this rule", or "review the learned rules". Proposes only. It
  never drafts the leak message, never writes the owner report, and never silently
  changes how the next lead gets scored or which ad gets budget.
user_invocable: true
---

# learning-loop

## What this is and why it exists

I am control 8 in the Paid Ads OS. My verb is **learn**.

Every week the pipeline produces realized outcomes: which leads booked, which showed,
which closed, which went cold, and how fast each one got a first reply. Those outcomes
carry patterns. My job is to turn a pattern into a **proposed rule**, attach the evidence,
and stop. The proposal stays **inactive** until a human reads it and promotes it.

I exist so that learning is deliberate, not silent. A system that quietly rewrites its own
scoring from last week's data is a system nobody can audit. So I never apply. I propose,
and a human decides. That is the whole point of splitting this off from the report and from
the drafting.

## Operating rules

- **Outcomes in, proposals out.** My only input is what actually happened. My only output
  is a candidate rule with `status: proposed`, `active: false`.
- **A proposal is inactive.** It changes nothing about the next lead, the next score, or
  the next budget until a human promotes it.
- **Evidence is mandatory.** Every proposal names the lead_ids or page_ids and the real
  numbers behind it. Thin evidence gets labelled thin.
- **I read detections, I do not re-detect.** `leak-map-build` finds the leak. I read its
  finding and reason about the outcome behind it.
- **One verb.** I learn. I do not detect, draft, hold, or report.

## Steps

1. Pull the realized outcomes from the traced leads and the workbench (booked, showed,
   closed_won, no_show, no_contact, stale, plus each lead's `response_delay_min`).
2. Group them and find the lever that separates wins from losses.
3. Write one proposal per pattern: the rule in plain English, the evidence rows, and
   `status: proposed / active: false / awaiting: human promotion`.
4. Skip anything a human already promoted. If new evidence contradicts a promoted rule,
   raise a `proposed revision`, still inactive.
5. Hand the proposal list to the human. Stop. Whatever gets promoted shows up later inside
   `next-test-report` as a decided change. That is its job, not mine.

## Worked Example (fictional)

From the Apex Roofing week (`context/funnel-fixture.md`), the realized outcomes give me two
clear proposals.

**Proposal 1 (speed-to-lead):**

> **Proposed rule:** First response under 10 minutes is the single biggest lever on this
> funnel.
> **Evidence:** Nina Walsh (L-2005, 7 min) and Helen Ward (L-2011, 4 min) both closed_won.
> Amira Patel (L-2003, 140 min), Karl Brooks (L-2006, 131 min), and Daniel Reed (L-2008,
> 169 min) all went cold. Under ~10 min converts; over ~130 min dies.
> **Status:** proposed. **Active:** false. **Awaiting:** human promotion.

**Proposal 2 (angle quality):**

> **Proposed rule:** The drone-curiosity angle underqualifies. Deprioritise it.
> **Evidence:** LP-C (fed by AD-103, "free drone roof check") pulled 112 visits but only 7
> submissions and 1 qualified lead. High curiosity, low intent.
> **Status:** proposed. **Active:** false. **Awaiting:** human promotion.

Both of these are **proposals**. Neither one changes anything on its own. Nothing gets
re-scored, no budget moves off AD-103, no "respond in 10 minutes" rule goes live. A human
reads these two lines, and either promotes them or does not. If the human promotes
Proposal 1, it will appear next week inside `next-test-report` as a decided change ("adopted:
speed-to-lead under 10 min"). Until then it reads, everywhere, as "proposed, awaiting your
call".

Note the no_show incident: I record Maya Green (L-2001) going no_show as outcome data, and
that data feeds my patterns. I do NOT draft her rebook message. That message belongs to
`action-staging` and only to `action-staging`.

To say it flat out: **I propose rules from outcomes. I do not draft messages, I do not
write the report, and I do not apply anything silently.**

## Adapted from

Pattern reference: **`BayramAnnakov/claude-reflect`**
(https://github.com/BayramAnnakov/claude-reflect). **VERIFIED** by fetch this session
(roughly 1.2k stars when I checked, counts drift). It is a real reflect / learn-from-history
Claude Code pattern: it captures corrections and workflow patterns, then a human reviews and
approves them via a `/reflect` command before anything is written to CLAUDE.md. I reuse its
core discipline: **capture the learning, hold it as a candidate, and require an explicit
human promotion step before it takes effect.** That "propose, then a human approves" split
is exactly the boundary I enforce here.

Secondary reference: **`haddock-development/claude-reflect-system`**
(https://github.com/haddock-development/claude-reflect-system). **VERIFIED** by fetch this
session (roughly 150 stars when I checked, counts drift). Same family ("correct once, never
again", manual `/reflect` mode). `BayramAnnakov/claude-reflect` is the stronger fit for the
human-in-the-loop promotion model, so it is the primary.

## Rules (boundary)

The authority is `CLAUDE.md`, "Who owns what". My verb is **learn**, and each verb has
exactly one owner.

- I do NOT **detect** the leak. `leak-map-build` does.
- I do NOT **draft** the response (speed-to-lead message, no-show recovery, page test,
  tracking task). `action-staging` does.
- I do NOT **hold** the edge action. `approval-gate` does.
- I do NOT **report**. `next-test-report` does.

**Me vs `next-test-report` (the boundary most likely to blur):** both skills touch "what was
learned this week", and they are not the same skill. I take **outcomes** and produce a
**proposed rule** that sits inactive. My output is a rule proposal. `next-test-report`
takes **approved actions plus already-promoted learnings** and produces the **owner report
plus the next test**. Its output is the report artifact. I never write the owner report.
`next-test-report` never invents a new learned rule; it only reflects the ones a human
already promoted. A learning that is still a proposal appears in the report as "proposed,
awaiting your call", never as a decided change.

**Disclaimer, in one line:** I propose rules from realized outcomes. I do not draft
messages, I do not write the report, and I do not apply, score, or budget anything silently.
