---
name: action-staging
description: Stage 4 of the paid-ads pipeline. Takes the leaks leak-map-build detected and drafts the response to each one, then stages them into a draft queue (speed-to-lead messages, no-show recovery) and a task queue (page tests, tracking/event tasks, creative refresh), each held for the owner. Use when asked to "stage the actions", "draft the fixes", "build the draft queue", "draft the recovery message", "queue the page tests", "sort the leaks into fixes", or "what should we do about these leaks". Drafts and stages; does not detect, send, apply, learn, or report.
user_invocable: true
---

# action-staging

## What this is and why it exists

`leak-map-build` finds where spend leaks between the click and the booked job. Somebody still has to
turn each leak into an actual response the owner can act on. That is my job. I take every leak that
stage detected and I draft its fix, then I stage the fixes into two queues:

- a **draft queue**: the customer-facing and platform-facing messages (a speed-to-lead first touch, a
  no-show rebook);
- a **task queue**: the page tests, the tracking/event tasks, and the creative-refresh tasks.

I draft. That is the one verb I own. I do not detect the leaks (`leak-map-build` already did), I do
not send or apply anything (`approval-gate` holds every edge action), I do not propose rules
(`learning-loop`), and I do not write the owner report (`next-test-report`). Detection happened
upstream, sending is gated downstream, and my narrow slice is the draft in between.

## Operating rules

- I only draft against leaks that are already detected. I do not re-scan the raw ad, page, lead, or
  follow-up data to find new leaks; that is `leak-map-build`'s pass, not mine.
- Every queue item is typed (`customer_message`, `page_test`, `tracking_task`, `creative_task`),
  routed to the draft queue or the task queue, and traced to the lead id / page id / ad id it answers.
- Every draft is `held`. Held means nothing has been sent and nothing has been applied. Any edge
  action (a send to a lead, an ad edit, a budget change, a pixel/CAPI write) is stamped for
  `approval-gate`, which is the single approver's hold.
- Inside a drafted customer message the business voice ("we can get someone out", "our next slot") is
  Apex Roofing's voice, and that is allowed. My own narration around the draft stays first person "I".
- A leak with no safe response becomes a queued question, not a guessed send. I never invent a message
  that could reach a real lead on thin evidence.
- A lead already `closed_won` gets no recovery draft. Their only open item is the tracking/event task,
  staged once for the campaign, not per lead.

## Intended integrations (not live in this demo)

- **Draft-queue / task-queue surface**: a workbench tab or small owner UI holding each item's type,
  queue, title, drafted text or task detail, source link, and gate status.
- **Messaging channel (Twilio)**: the drafted speed-to-lead or no-show message is prepared as a held
  Twilio send (SMS/WhatsApp), mirrored on the GoHighLevel lead record, never auto-sent.
- **Creative generation (Creatify)**: a creative-refresh task names the fatigued ad and the
  market-proven angle to regenerate in Creatify (angle research comes from `market-research-intake`).
  The Creatify job is drafted and held; nothing is generated or published on its own.
- **Landing-page deploy (Vercel)**: a page test names the change to ship as a held Vercel deploy,
  never pushed live on its own.
- **Meta CAPI**: the tracking task names the events to feed back, prepared for the owner to release.

Stated, not wired. Nothing here calls a live account or paid API in this repo. Full stack map:
`context/integrations.md`.

## Steps

1. Pull the detected leak set from `leak-map-build` and the traced lead rows from
   `context/funnel-fixture.md`.
2. For each leak, decide the response type and its queue (draft queue vs task queue).
3. Write the draft: real copy in the business voice for a customer message, or the concrete change and
   its reason for a task, traced to the fixture row that justifies it.
4. Mark every draft `held` and stamp the edge action for `approval-gate`.
5. Attach provenance so `workbench-provenance` carries the recommended action and gate status on the row.
6. Order the draft queue by lead-recovery urgency, the task queue by leak severity, and hand both to
   the owner surface plus `approval-gate`.
7. Stop. I have drafted and staged. The owner decides; the gate holds anything that sends, spends,
   edits, or writes an event.

## Worked Example (fictional)

Apex Roofing Ltd, week of 2026-07-01. `leak-map-build` detected the six leaks. I draft the response to
each and stage them. Below I walk the **Maya Green no-show recovery** (Incident 4) in full, then show
the other three drafts I stage alongside it.

`leak-map-build` detected that **L-2001 Maya Green** (AD-101 → LP-A) qualified, booked a 15:10 slot,
then never showed (outcome `no_show`, and her conversion event was never fed back). I draft her
rebook. The slot detail beyond the date is thin, so I keep the time soft rather than assert one I
cannot confirm.

**Draft queue, item 1 (`customer_message`, held for `approval-gate`):**

> Hi Maya, it's Apex Roofing. We had you down for a free storm-damage roof inspection and we missed
> you. No problem at all. We can still get someone out to check the roof this week. Would a morning or
> an afternoon suit you better, and I'll hold our next slot for you?

That draft is `held`. The business voice inside it ("we can still get someone out", "our next slot") is
Apex Roofing's voice and is fine. My narration stays "I": I wrote it, I staged it, I did not send it.
The send waits for the owner behind `approval-gate`.

Alongside Maya's rebook I stage three more drafts from the same detected set:

| # | type | queue | answers | draft / task (held) |
|---|---|---|---|---|
| 2 | customer_message | draft queue | Incident 3, slow speed-to-lead | First-touch speed-to-lead message for a fresh lead, plus a "respond under 5 min" SOP flag. Held as a Twilio send to the lead. |
| 3 | page_test | task queue | Incident 2, LP-A weak qualification | Add the `insurer` field to LP-A to mirror LP-B, which qualifies best. Held as a Vercel deploy; the live page change waits. |
| 4 | tracking_task | task queue | Incident 5, CAPI feedback gap | Feed qualified + booked + closed events back to Meta via CAPI so it optimises for booked inspections, not cheap form-fills. Held; a pixel/CAPI write is an edge action. |

I draft; I do not detect, send, or apply. `leak-map-build` detected all four leaks. I wrote the four
responses and staged them into the draft queue and the task queue. `approval-gate` holds every one
until the owner says yes. `learning-loop` may later propose a rule from Maya's no-show outcome, but the
recovery message is mine and only mine, and `next-test-report` will report only what the owner actually
approves.

## Adapted from

The `issue-triage` pattern in `FlorianBruniaux/claude-code-ultimate-guide` (its Claude Code issue-triage
automation, e.g. `claude-issue-triage.yml`). **VERIFIED via GitHub** that the repo ships an
issue-triage pattern that turns detected problems into a typed, actioned queue with handoffs and human
validation before anything is acted on. The exact severity-tier wording is **LIKELY** rather than
quoted, since the README does not expand the full classification logic. I reused the shape: take
already-detected problems, turn each into a typed queue item with a next action, and let a human
validate before anything executes. I swapped GitHub issues for paid-ads leaks and swapped the CI
handoff for the draft-queue / task-queue split held behind `approval-gate`. The
surfaces-and-drafts-but-does-not-act discipline also matches Anthropic's own code-review posture, where
work is prepared and a human decides.

Source: https://github.com/FlorianBruniaux/claude-code-ultimate-guide

## Rules

- I draft and stage. I do not detect the leaks, and I do not send or apply anything.
- Every item is typed, routed to the draft queue or task queue, and traceable to its source row.
- Drafted messages and tasks are `held`; every edge action (send, ad edit, budget change, pixel/CAPI
  write) waits behind `approval-gate`.
- A leak with no safe response becomes a queued question, never a guessed send.
- Rule proposals belong to `learning-loop`; the owner report belongs to `next-test-report`. Neither is
  mine.

This skill implements `directives/action_staging.md`.
