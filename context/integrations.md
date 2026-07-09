# Integrations: the stack this system maps onto (intended, not wired)

This file is the stack map. It names the tool each part of the paid-ads system would use in a live
build and where it sits in the flow. **None of it is wired in this repo.** Every skill runs on the
staged fixtures in `context/`; nothing here logs into an account, spends money, sends a message, or
fires a tracking event. The tools are named as **intended integrations** so the boundary is legible:
you can see exactly which surface each edge action would touch, and therefore exactly what
`approval-gate` is holding.

## The runtime the skills deploy into

The same ten-plus skills deploy two ways, matching Autoage's two delivery routes:

- **Claude Code (System Pack route).** For an AI-native buyer, the skills, directives, and
  executions install into the buyer's own agentic OS (Claude Code), and the buyer's Claude Code is
  the orchestration surface. This repo is that pack in reference form.
- **Hermes (AI Employee route).** For a buyer who wants the paid-ads role handled without operating
  the AI layer, the identical skills deploy into **Hermes**, the autonomous AI-Employee runtime.
  Hermes runs the pipeline on a schedule and presents the owner a clean work surface, approvals,
  and logs, while the same `approval-gate` still holds every edge action. The runtime changes; the
  boundary, the directives, and the one-verb-per-skill ownership map do not.

## The stack, by stage

| Part of the system | Tool (intended) | Where it sits | Read or write |
|---|---|---|---|
| Ad performance data (spend, clicks, leads) | **Meta** (Marketing API / lead forms) | `ad-page-data-intake` reads it | Read only |
| Competitor ads / market study | **Apify** scrape of the **Meta Ad Library** | `market-research-intake` reads it | Read only |
| Landing pages | **Vercel** | pages Apex's traffic lands on; a page test ships as a held Vercel deploy | Write is an edge action |
| CRM / lead records (system of record) | **GoHighLevel** | the lead rows the workbench mirrors and drills back to | Read; any write-back is gated |
| Booking / calendar | **Cal.com** | the booking surface and the **no-show source of truth** (booked vs showed) | Read; booking changes are gated |
| Speed-to-lead + no-show SMS | **Twilio** | the held send `action-staging` drafts | Send is an edge action |
| Creative generation | **Creatify** | a creative-refresh task opens a held Creatify job | Publish is an edge action |
| Conversion feedback to the platform | **Meta CAPI** (pixel / Conversions API) | the tracking task feeds qualified/booked/closed events back | Write is an edge action |
| Deterministic joins, routing, report writer | Python (`executions/`) | the funnel join, the router, the report writer | Local compute, no external call |

## The write surfaces `approval-gate` holds

Reads are free; every **write to the outside world** is an edge action held behind `approval-gate`.
Naming the concrete surface makes the hold auditable:

- **Twilio** - a drafted speed-to-lead or no-show recovery message is prepared as a **held Twilio
  send**, never auto-sent (Maya Green's rebook, Incident 4).
- **Vercel** - a landing-page test is prepared as a **held Vercel deploy**, never pushed live on its
  own (the LP-A insurer-field test, Incident 2).
- **Meta** (ad edit / budget) - any ad edit or budget change to the live Meta account waits
  (the AD-112 / fatigue calls, Incident 6).
- **Meta CAPI** - a conversion-event write back to Meta is explicitly an edge action and is held
  (the qualified/booked feedback write, Incident 5).
- **Creatify** - generating and publishing a new creative is held; the angle may be researched and
  the job drafted, but the publish waits for the owner.

## How the lead record flows through the stack

1. A lead enters through **Meta** (lead form or landing-page click on a **Vercel** page).
2. The lead record lands in **GoHighLevel**, the CRM system of record. The workbench's lead rows
   **mirror** the GoHighLevel record and drill back to it; `workbench-provenance` keeps that link
   honest.
3. First touch is a **Twilio** message (speed-to-lead), and the booking lands on **Cal.com**.
4. Whether the lead **showed** is read from **Cal.com** (the no-show source of truth); a no-show
   triggers a held **Twilio** recovery draft.
5. On a real outcome, the conversion event is fed back to **Meta CAPI** so the platform optimises
   for booked inspections, not cheap form-fills.
6. Every write in steps 3-5 is an edge action held behind `approval-gate`. The reads in steps 1-2
   and the market study via **Apify** / **Meta Ad Library** are free.

## Related

- `CLAUDE.md`: the system shape and the who-owns-what ownership map
- `context/funnel-fixture.md`: the staged numbers and the six leak incidents
- `context/market-fixture.md`: the staged competitor ads (Apify + Meta Ad Library)
- `context/decisions-log.md`: the standing rules (read live, write never; the gate is unconditional)
