# Directive: action-staging (pipeline stage 4)

## Goal

Turn every leak `leak-map-build` detected into a drafted response the owner can act on, and stage
those responses into two queues: a **draft queue** (the customer-facing and platform-facing messages)
and a **task queue** (the page tests, tracking/event tasks, and creative-refresh tasks). I draft the
fix for each incident. I do not detect the leaks, I do not send or apply anything, I do not propose
rules, and I do not write the owner report.

The point of this stage is separation of concerns. Detection already happened. Sending is gated.
Learning and reporting are other skills. My single job is the draft: for each leak, what is the exact
response, in what type of queue item, with what next action, held for the owner.

## Inputs

- The detected leak set from `leak-map-build` (each leak with its evidence and its stage: page
  mismatch, weak qualification, slow speed-to-lead, no-show, tracking gap, wasted spend).
- The ad-angle research from `market-research-intake` (which market angles are proven and which are
  a gap), so a creative-refresh task names a real angle to regenerate in Creatify, not a guess.
- The traced lead rows from `context/funnel-fixture.md` (lead id, name, delay, channel, outcome,
  event_feedback_sent) so a drafted message names the right lead and reason.
- The page-variant and ad-level rows, for page tests and creative-refresh tasks.
- The business voice for customer-facing copy (Apex Roofing's voice) from `context/business-profile.md`.

## Steps

1. Read the detected leak set. I do not re-scan the raw sources to find new leaks; that is
   `leak-map-build`'s pass, not mine. If a leak is not on the detected list, it does not get a draft.
2. For each detected leak, decide the response type:
   - customer message (speed-to-lead first-touch, no-show recovery rebook) → draft queue; the send
     is a held Twilio message, mirrored on the GoHighLevel lead record
   - page test (add a field, rewrite an angle, unpair an ad from a page) → task queue; the change
     ships as a held Vercel deploy
   - tracking/event task (send qualified + booked + closed events back to the platform via Meta
     CAPI) → task queue
   - creative task (regenerate a fatigued ad in Creatify against a market-proven angle from
     `market-research-intake`, confirm a paused ad stays paused) → task queue
3. Write the draft. For a customer message, write the actual copy in the business voice. For a task,
   write the concrete change and the reason, traced to the fixture row that justifies it.
4. Mark every draft `held`. Any edge action (a send to a lead, an ad edit, a budget change, a
   pixel/CAPI write) is stamped for `approval-gate`. Held means nothing has left and nothing is applied.
5. Attach provenance: each queue item points back to the lead id / page id / ad id and the leak stage
   it answers, so `workbench-provenance` carries the recommended action and gate status on the row.
6. Order the draft queue by lead-recovery urgency and the task queue by leak severity, and hand both
   to the owner surface plus `approval-gate`.
7. Stop. I have drafted and staged. The owner decides; `approval-gate` holds anything that sends,
   spends, edits, or writes an event.

## Edge cases

- A leak with no safe response (ambiguous evidence): I stage a question in the queue rather than a
  drafted send. I do not guess a message that could go to a real lead.
- A lead already marked `closed_won` (Nina L-2005, Helen L-2011): no recovery draft; their only open
  item is the tracking/event task, which I stage once, not per lead.
- A no-show whose slot detail is missing: I draft a warm rebook that does not assert a specific
  time I cannot confirm, and I flag the missing slot for the owner.
- A paused ad that is correctly paused (AD-112, GBP 32 for 0 leads): the task is "confirm it stays
  paused", not a draft to relaunch it.
- Duplicate leaks pointing at the same fix (two leads both slow speed-to-lead): one SOP task, not one
  per lead, plus the per-lead first-touch drafts where a real lead is still recoverable.

## Boundary (one verb per skill per incident)

I own **draft**. Per the ownership map in `CLAUDE.md`:

- `leak-map-build` **detects** the leak and attaches evidence. I do not detect.
- I **draft** the response to each detected leak.
- `approval-gate` **holds** every edge action until the owner releases it. I do not send or apply.
- `learning-loop` turns outcomes into a **proposed** rule. I do not propose rules.
- `next-test-report` assembles approved actions + promoted learnings into the **owner report**. I do
  not report.

Worked instance: on the Maya Green no-show (Incident 4), `leak-map-build` detected the
booked-but-not-showed; I draft her rebook message; `approval-gate` holds the send. Same incident,
three skills, three verbs, no overlap.

## Changelog

- 2026-07-05: Initial directive. Stage 4 draft queue + task queue, held for `approval-gate`.
  Boundary fixed against the `CLAUDE.md` ownership map (draft only; no detect / send / learn / report).
- 2026-07-09: Named the concrete held write surfaces per response type (Twilio send mirrored on the
  GoHighLevel record, Vercel page deploy, Meta CAPI event write, Creatify creative regeneration).
  Added `market-research-intake`'s ad-angle research as the input a creative-refresh task draws its
  angle from. Tools named as intended integrations only; nothing wired. Stack map:
  `context/integrations.md`.
