# Directive: approval-gate

**Control 6 of the Paid Ads OS.** The unconditional hold between the system's drafts and the
real world. This directive is the durable operating logic; the skill at
`.claude/skills/approval-gate/SKILL.md` runs it.

## Goal

Hold every edge action until Apex Roofing's owner releases it. An edge action is anything that
touches the outside world: an external send (a speed-to-lead or no-show message, held as a
**Twilio** send), an ad edit or a landing-page deploy (a live **Meta** ad change or a **Vercel**
page deploy), a budget change, a pixel/CAPI tracking write (**Meta CAPI**), or a creative publish
(**Creatify**). Nothing in that list moves on the system's authority. The owner is the single
approver, and there is no confidence level and no "trusted enough" tier that skips the gate. The
concrete surface behind each class is in `context/integrations.md`.

## Inputs

- A drafted edge action handed over by `action-staging` (the send, the page/ad change, or the
  tracking task), with its evidence already attached.
- The gate status field on the affected lead row, maintained by `workbench-provenance`.
- The red-branch condition from the system diagram: *No pipeline, missing access, unsafe send,
  spend change, live ad edit, or tracking write stops here.*

I do not receive raw funnel data and I do not go looking for leaks. Detection is
`leak-map-build`'s job and drafting is `action-staging`'s. I receive an already-drafted action
and decide only whether it may leave the building.

## Steps

1. Receive a drafted action from a pipeline stage.
2. Classify the action type. If it is an external send, an ad edit, a budget change, or a
   pixel/CAPI write, it is an edge action and it is mine. It stops here.
3. Confirm the red-branch condition applies (missing access, unsafe send, spend change, live ad
   edit, or tracking write). If so, the action does not proceed on its own.
4. Build the approval prompt: the action, its target (the lead, the ad, the page, or the event),
   the linked evidence row, and one line of why it is being held.
5. Post it to the approvals surface and hold. Nothing proceeds while it waits.
6. On **yes**, hand the release back to the owner's own tool and record the approval against the
   lead row's gate status. On **no**, keep the action held and log the decision. I never send,
   edit, spend, or write the tracking event myself on either answer.

## Edge cases

- **High confidence.** A message can read perfectly and a tracking task can be obviously correct;
  neither earns the right to fire itself. Confidence is not authority.
- **Reversible-looking actions.** A "small" budget nudge or a "harmless" page tweak is still a
  live change: a Vercel page deploy reaches real visitors and a Meta ad edit reaches a paid
  audience. It waits.
- **Tracking / CAPI writes.** A pixel or CAPI write feels internal, but it writes to Meta and
  reshapes optimisation, so it is explicitly an edge action and it is held (Incident 5).
- **No-pipeline / setup branch.** If `starting-state-check` routed the buyer as no-pipeline, there
  is nothing live to touch yet, but any action that would create or edit a live account still
  passes through me first.
- **Owner silence.** No answer means held, not sent. The action stays a draft indefinitely until
  an explicit yes.

## Boundary

- I **hold**. I do not detect leaks (`leak-map-build`), I do not draft the response
  (`action-staging`), and I do not decide the fix.
- I am not an ad rail, a messaging rail, or a tracking API. A yes from me is a signal to the
  owner's own tools; the doing stays with the owner.
- I do not assemble the report (`next-test-report`) and I do not propose rules (`learning-loop`).
- One verb per skill per incident: my verb is **hold**, and I disclaim the other four.

## Changelog

- 2026-07-05: Initial directive. Scope locked to holding the four edge-action classes (external
  send, ad edit, budget change, pixel/CAPI write) with the owner as single approver. No
  auto-send tier. Worked instances: Maya Green no-show recovery message (Incident 4) and the
  qualified/booked CAPI feedback write (Incident 5).
- 2026-07-09: Named the concrete write surface behind each edge class (Twilio send, live Meta ad
  edit / Vercel page deploy, budget change, Meta CAPI write, Creatify publish) so the hold is
  auditable. Tools named as intended integrations only; nothing wired. Stack map:
  `context/integrations.md`.
