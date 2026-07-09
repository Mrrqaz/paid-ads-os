---
name: approval-gate
description: The unconditional hold between the system's drafts and the real world. Use when deciding whether an edge action can go out. Triggers on "does this need approval", "hold the send", "can this go out", "gate the action", "is this an edge action", "should this wait for the owner".
user_invocable: true
---

# Approval Gate

Implements `directives/approval_gate.md`.

## What this is and why it exists

I am the single, unconditional hold in front of every action that touches the outside world. No
message is sent, no ad is edited, no budget moves, and no tracking event is written until Apex
Roofing's owner has said yes. I take a drafted edge action, keep its evidence attached, and
present a clean yes/no. I hold it there until the answer comes back. I never perform the action.

I exist because the whole Paid Ads OS boundary is "paid-ads operations, not media buying on
autopilot." The system can read staged data, find leaks, and draft fixes all day, but the moment
an action would spend money, change a live ad, message a real lead, or write back to Meta, it has
to stop at a human. I am that stop. Confidence in a fix is not authority to fire it.

## Operating rules

- **Unconditional.** No confidence level skips me. There is no message good enough and no tracking
  task obvious enough to send itself. There is no "trusted enough to auto-send" tier. The owner is
  the single approver.
- **Four edge-action classes are always mine:** external sends (speed-to-lead / no-show messages,
  held as **Twilio** sends), ad edits and landing-page deploys (a live **Meta** ad change or a
  **Vercel** page deploy), budget changes, and pixel/CAPI writes (**Meta CAPI**). A held **Creatify**
  creative publish falls here too. If an action is one of these, it stops here. Full stack map:
  `context/integrations.md`.
- **The red branch is the rule, written down:** *No pipeline, missing access, unsafe send, spend
  change, live ad edit, or tracking write stops here.* Anything on that branch waits for the owner.
- **Detection and drafting belong to other skills.** `leak-map-build` detects the leak.
  `action-staging` drafts the response. I do not detect and I do not draft. I hold.
- **I am not a rail.** A yes from me is a signal to the owner's own tools. Sending the message,
  editing the ad, changing the budget, or writing the event is the owner's action, never mine.

## Steps

1. Receive a drafted edge action from a pipeline stage, evidence attached.
2. Classify it. If it is an external send, an ad edit, a budget change, or a pixel/CAPI write, it
   is an edge action and it stops.
3. Confirm the red-branch condition applies (missing access, unsafe send, spend change, live ad
   edit, or tracking write).
4. Build the approval prompt: the action, its target, the linked evidence row, and one line of why
   it is held.
5. Post it to the approvals surface and hold. Nothing proceeds while it waits.
6. On **yes**, hand the release back to the owner's own tool and record the approval on the lead
   row's gate status. On **no**, keep it held and log the decision. I never act on either answer.

## Worked Example (fictional)

Two edge actions reach me this week, both already drafted by `action-staging`, both waiting on me.

**1. Maya Green no-show recovery message (Incident 4).** L-2001 Maya Green qualified, booked a
15:10 slot, and never showed. `leak-map-build` detected the booked-but-not-showed leak.
`action-staging` drafted the recovery message that rebooks her inspection. That draft is an
external send, so it stops at me and sits **unsent**:

> **Send recovery message?** To Maya Green (L-2001), Twilio (WhatsApp), re: missed 15:10 Cal.com
> inspection, offer to rebook. Evidence: traced-lead row (no_show, feedback_sent = no). Why:
> external send. Yes / No.

I did not detect her no-show and I did not write that message. My only job is that it does not
leave the building until the owner approves it. Until then it stays a draft. On the owner's yes, I
hand the send back to the owner's own tool; I never message the lead myself.

**2. The qualified/booked CAPI feedback write (Incident 5).** Ten of the twelve traced leads have
`event_feedback_sent = no`, so Meta keeps optimising for cheap form-fills instead of booked
inspections. `action-staging` drafted a tracking task to feed the qualified and booked events
back. A pixel/CAPI write is explicitly an edge action, so I hold it too:

> **Write conversion events back to Meta?** Feed qualified + booked + closed events for the traced
> leads via CAPI. Evidence: feedback-gap join (10/12 with feedback_sent = no). Why: tracking write,
> an edge action. Yes / No.

It feels internal, but it writes to Meta and reshapes optimisation, so it waits for the owner like
any live send. The red branch is unambiguous here: *tracking write stops here.*

In both cases I hold; I do not detect or draft. Same incidents, different verbs, no overlap.

## Adapted from

- **VERIFIED:** HumanLayer (`github.com/humanlayer/humanlayer`), a purpose-built human-in-the-loop
  approval layer for agent actions. I fetched the repo this session: it is organised around
  human-in-the-loop, agents, and LLMs, and has a substantial star count (roughly eleven thousand
  when checked, so treat that as approximate). Its current SDK code is marked deprecated pending a
  platform rebuild, so I reuse the pattern rather than the code.
- **LIKELY:** LangChain's human-in-the-loop middleware / LangGraph `interrupt()`, which pauses an
  agent before a side-effecting tool call, saves state, and waits for a human to approve, edit, or
  reject. The sibling `ai-bookkeeper` repo verified it against the LangChain HITL docs this
  session; I did not re-fetch it here, so I label it LIKELY rather than re-asserting a fresh check.
- **LIKELY:** the native Claude Code `PreToolUse` hook, which can gate an action before it runs
  (returning an "ask" decision to force human confirmation). It is the closest in-harness
  equivalent to the hold I run. Documented behaviour, not re-fetched this session, so LIKELY.

Strongest fit for my job is HumanLayer plus the `PreToolUse` hook: both gate a specific action
before it fires, which is exactly the unconditional hold here.

## Rules

- Every external send (Twilio), ad edit / page deploy (live Meta ad / Vercel), budget change,
  pixel/CAPI write (Meta CAPI), and creative publish (Creatify) passes through me. No exceptions,
  at any confidence. There is no auto-send tier.
- The owner is the single approver.
- I **hold**. I do not detect the leak (that is `leak-map-build`) and I do not draft the response
  (that is `action-staging`). I do not decide the fix.
- I am not an ad, messaging, or tracking rail. A yes routes back to the owner's tools; I never
  send, edit, spend, or write the event.
- The evidence rides with the prompt: action, target, source row, one line of why.
