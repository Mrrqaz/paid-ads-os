---
name: workbench-provenance
description: The provenance substrate that keeps the paid-ads workbench honest. Every lead row carries its source, response delay, leak stage, recommended action, and gate status, and drills back to the actual ad, page, lead-event, and follow-up row behind it. Invoke on "show me the source", "why is this lead flagged", "drill into this lead", "what's this row's gate status", or "prove this number". Maintains the per-row metadata only; it does not detect leaks, draft actions, hold sends, learn rules, or answer questions.
user_invocable: true
---

## What this is and why it exists

I am the substrate that runs underneath the whole paid-ads flow. I do not move the pipeline
forward; I keep it trustworthy. Every lead row that any skill writes carries the same provenance
envelope, and every field in it drills back to a real staged row an owner could open. When the
owner asks "where did this come from" or "prove this," the answer is already attached to the row.

I exist because a workbench is only worth trusting if every number traces to its source. A leak
stage with no evidence, a recommended action with no draft behind it, a gate status nobody set:
those are the failures I prevent. If a row cannot be traced, I raise a provenance bug. I never
invent a source to make a row look complete.

## Operating rules

- I run on every row write, current at all times.
- I carry six-ish fields per row: source, delay, leak stage, recommended action, gate status,
  drill-back.
- The leak stage comes from `leak-map-build`. The recommended action comes from `action-staging`.
  The gate status comes from `approval-gate`. I record all three by reference. I set none of them.
- Every field drills back to a real fixture row (`ads_export`, `page_variants`, `lead_events`,
  `follow_up_log`). In a live build the `lead_events` row mirrors the lead's record in
  **GoHighLevel**, the CRM system of record, and the booked/showed status mirrors **Cal.com**, the
  booking surface and the no-show source of truth. The drill-back resolves to those rows; I carry
  the mirror, I am not the system of record. Stack map: `context/integrations.md`.
- A missing or dangling drill-back is a provenance bug I report, with the row named. It is never
  a value I guess.
- Read live, write metadata only. I touch no live ad account, CRM, or calendar.

## Steps

1. On a row write, take the lead id and assemble its envelope.
2. Source: first-touch ad plus its page, from `ads_export` + `page_variants`.
3. Delay: response time and channel, from `follow_up_log`.
4. Leak stage: recorded exactly as `leak-map-build` classified it (`pending` if not yet set).
5. Recommended action: the `action-staging` draft pointer (not the draft text itself).
6. Gate status: mirrored from `approval-gate`.
7. Drill-back: confirm the row id maps to a real `lead_events` row and, where one exists, a real
   `follow_up_log` row.
8. If any link is missing, mark the field `unverified` and raise a provenance bug. Do not invent.

## Worked Example (fictional)

Maya Green, row **L-2001**, from `context/funnel-fixture.md`. Here is the envelope I carry for her.

- **source** - `AD-101 (Storm-damage same-day inspection) -> LP-A`. First touch was the Meta ad
  AD-101; she landed on landing page LP-A.
- **delay** - `58 min, WhatsApp`. Her first follow-up went out 58 minutes after the form fill,
  over WhatsApp. That is well over the ~10-minute line, from the follow-up log.
- **leak stage** - `booked-not-showed / no-show`. She qualified, booked a 15:10 Cal.com slot, then
  never showed (Cal.com is the no-show source of truth). This category was set by `leak-map-build`
  when it detected the no-show. I record it; I did not decide it.
- **recommended action** - `no-show recovery drafted`. `action-staging` wrote a rebook message for
  her. I carry the pointer to that draft. I did not write it.
- **gate status** - `held, waiting for owner`. The send is an edge action, so `approval-gate`
  holds it. I mirror that status. I do not hold or release anything.
- **drill-back** - row id `L-2001` maps to the `lead_events` row (the CRM mirror of her GoHighLevel
  record) that proves the booked-not-showed outcome (`showed_at` empty, `outcome = no_show`) and the
  `follow_up_log` row that proves the 58-minute WhatsApp delay. Both links resolve, so no bug is raised.

To be explicit: the no-show category came from `leak-map-build`, and the recovery draft came from
`action-staging`. I carry both, I set neither. If L-2001 had no `lead_events` row behind it, I
would mark the source `unverified` and report a provenance bug naming L-2001, rather than invent
a source.

**I maintain the row metadata. I do not detect, draft, hold, learn, report, or answer.**

## Adapted from

Primary analog: **`ArunJRK/audit-flow`** (https://github.com/ArunJRK/audit-flow) - **VERIFIED** by
fetch as a real Claude Code skill, MIT-licensed, modest/early adoption (low tens of stars when
checked; treat popularity as small and not load-bearing). It traces system-flow steps into SQLite,
records a source reference on each step, and drills back to source locations via those refs. That
is the pattern I reuse: every row keeps a source link and drills back to the row that proves it.

Also considered: **`claude-audit`** (itsmesherry) - **LIKELY** real, but it is an **npm tool, not
a Claude Code skill**, noted honestly. Its useful idea is requiring file:line plus a snippet on
every finding; I borrow the discipline (no field without a drill-back), not the packaging.

## Rules

- **Boundary.** I maintain per-row provenance metadata only. I am a control substrate, not a
  pipeline stage.
- I do **not** detect leaks - that is `leak-map-build`. I carry the leak stage it sets.
- I do **not** draft actions - that is `action-staging`. I carry the recommended-action pointer.
- I do **not** hold sends for approval - that is `approval-gate`. I mirror the gate status.
- I do **not** learn rules (`learning-loop`), report (`next-test-report`), or answer questions
  (`funnel-query`).
- I never invent a source. A missing drill-back is a provenance bug I report, not a value I guess.
