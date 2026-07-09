# Paid Ads OS: reference implementation

This is a sanitized, fictional reference implementation of an agentic **paid-ads lead-gen
system**: the kind of system that turns a week of ad, page, lead, follow-up, and outcome data
into a set of approved fixes, without ever touching a live ad account on its own. It companions
the Paid Ads system's portfolio demo. **It is a reference/example implementation, not the live
production source.**

The worked example throughout is **Apex Roofing Ltd**, a fictional Northampton roofing company
running a Meta "free storm-damage roof inspection" lead campaign. See `context/business-profile.md`.

## The boundary this system respects

This system does **paid-ads operations, not media buying on autopilot.** It reads staged ad and
funnel data, finds where spend leaks between the click and the booked job, drafts the fixes, and
stages them for the owner. It never spends, never edits a live ad, never fires a tracking pixel
or CAPI event, and never messages a lead on its own. Every one of those is an **edge action**
held behind `approval-gate`. The owner is the single approver.

## The 3-layer pattern

Mirrors the Autoage operating architecture:

- **Directives** (`directives/`) - the SOP for each skill: goal, inputs, steps, edge cases, the
  boundary. The durable operating logic.
- **Orchestration** (the skills in `.claude/skills/`, and a human): reads the directives, runs
  the skills in order, handles the judgment calls, holds the gates.
- **Executions** (`executions/`): deterministic Python. Joins, categorisation, and the report
  writer. No model needed to sum spend or join two CSVs on a lead id.

## System shape

The diagram this repo is built from has **5 pipeline stages** across the top and **4 controls**
underneath. This repo is those 9, plus a 10th read-side skill (`funnel-query`) for the owner's
questions, which the diagram implies but doesn't draw its own box for, plus an 11th market-side
intake skill (`market-research-intake`) that studies the competition the diagram assumes but does
not draw. Eleven skills in total.

**Pipeline (5 stages):**
1. `starting-state-check` - branch the buyer: existing pipeline leaking after the click, or no
   pipeline yet and setup needed. Build the input list.
2. `ad-page-data-intake`: import the staged ad export, page variants, lead events, and
   follow-up logs. Normalise them. Touch no live account.
3. `leak-map-build`: join clicks → leads → qualified → booked → showed → closed, plus response
   time and missing feedback, and **surface every leak** with its evidence.
4. `action-staging` - **draft** the responses: speed-to-lead messages, no-show recovery, page
   tests, tracking/event tasks. Build the draft queue and the task queue.
5. `next-test-report`: assemble the **approved** actions and the **promoted** learnings into
   the owner report and the next test to run.

**Controls (4):**
6. `approval-gate`: the unconditional hold. External sends, ad edits, budget changes, and
   pixel/CAPI writes wait for the owner.
7. `workbench-provenance`: every lead row carries source, delay, leak stage, recommended
   action, and gate status, current on every write.
8. `learning-loop`: realized outcomes (booked, showed, closed, no-show) become a **proposed**
   rule that stays inactive until a human promotes it.
9. `cost-and-risk-control`: decides deterministic-vs-model for each step, keeps everything on
   fixtures, no paid APIs in the demo.

**Read-side (10th):**
10. `funnel-query`: answers the owner's plain-English questions strictly from the staged rows,
    citing the row behind each figure. Reads only; never edits, never re-runs the pipeline.

**Market-side (11th):**
11. `market-research-intake`: studies the market Apex advertises into. Reads the staged competitor
    ads (an Apify scrape of the Meta Ad Library) and emits **ad-angle research** showing which
    angles the market rewards and which Apex is or isn't running, handed to `action-staging` so a
    creative refresh names a proven angle. Research only; it does not detect Apex's leaks, draft
    creative, open a Creatify job, or touch a live account. Its verb (**research the market**) is
    new and overlaps no other skill's.

## Who owns what (the ownership map: read this before touching any skill)

This is the authority for skill boundaries. It exists because a sibling repo once shipped a bug
where two skills independently claimed the same incident. Here the boundary is written down
**before** the skills are built. The rule is one verb per skill per incident:

**detect → draft → hold → learn → report**, and each verb has exactly one owner.

| Verb | Owner | Owns | Does NOT |
|---|---|---|---|
| detect | `leak-map-build` | finding every leak (page mismatch, weak qualification, slow speed-to-lead, no-show, tracking gap, wasted spend) and attaching its evidence | draft fixes, hold sends, propose rules |
| draft | `action-staging` | writing the response to each detected leak: the speed-to-lead message, the no-show recovery, the page test, the tracking task | detect leaks, send anything, apply anything |
| hold | `approval-gate` | holding every edge action (send, ad edit, budget change, pixel/CAPI write) until the owner releases it | detect, draft, or decide the fix |
| learn | `learning-loop` | turning realized outcomes into a **proposed** rule, inactive until promoted | draft the leak response, assemble the report, apply a rule silently |
| report | `next-test-report` | assembling approved actions + promoted learnings into the owner report + next test | detect, draft, learn, or claim an unapproved action was taken |

Substrate and edges (no incident-verb overlap):

- `workbench-provenance` maintains the per-row metadata (source, delay, leak stage, recommended
  action, gate status). It **holds** state; it does not detect, draft, send, or answer.
- `funnel-query` **answers** from the staged rows. It does not detect, draft, hold, learn, or
  report. It's the read side.
- `starting-state-check` owns the **branch** (leaking pipeline vs no-pipeline/setup) and the
  input list. Routing only.
- `ad-page-data-intake` owns **importing/normalising** the four sources. Bringing data in only.
- `market-research-intake` owns **studying the market** (competitor ads from the Meta Ad Library via
  Apify) and emitting ad-angle research. Its verb is new. It does not import Apex's own sources,
  detect Apex's leaks, or draft creative.
- `cost-and-risk-control` owns the **deterministic-vs-model routing** and the no-paid-API
  discipline. It routes work; it does not categorise or join itself.

### The one boundary most likely to blur, fixed explicitly

**`next-test-report` (stage 5) vs `learning-loop` (control 8)** both touch "what we learned this
week". They are not the same:

- `learning-loop` takes **outcomes** and produces a **proposed rule** ("first response under 10
  min is the biggest lever") that sits inactive. Its output is a rule proposal.
- `next-test-report` takes **approved actions + already-promoted learnings** and produces the
  **owner-facing report + next test**. Its output is the report artifact.

`learning-loop` never writes the owner report. `next-test-report` never invents a new learned
rule; it only reflects the ones a human already promoted. If a learning is still a proposal, it
appears in the report as "proposed, awaiting your call", not as a decided change.

## The worked incidents (fixed cast)

The six leak incidents and their per-verb owners are in `context/funnel-fixture.md`. Do not
invent new incidents or new named entities (ads AD-1xx, pages LP-A/B/C, the 12 traced leads).
When a skill needs a worked example, it uses **its own** verb on one of those incidents and
disclaims the other verbs. For instance: `leak-map-build` walks through *detecting* the Maya
Green no-show; `action-staging` walks through *drafting* her recovery message; `approval-gate`
walks through *holding* that message. Same incident, three skills, three different verbs, no
overlap.

Note: **Apex Roofing** also appears as a contractor bill in the sibling `ai-bookkeeper-os` repo.
That's deliberate shared-universe continuity (one roofing firm that advertises for its own leads
here and does subcontract work there), not a mistake. The repos are self-contained.

## Operating principles

- Read live, write never. Everything runs on staged fixtures.
- One verb per skill per incident. The ownership map above is the authority.
- Prepared, not done. Nothing is "sent" or "applied" unless the owner approved it.
- Learned rules are proposals until a human promotes them.
- Cite the row. Every surfaced number and every answer traces to a fixture row.

## Runtime and stack (intended integrations, not wired)

The same eleven skills deploy two ways: into the buyer's own **Claude Code** (the System Pack
route, which this repo is the reference form of), or into **Hermes**, the autonomous AI-Employee
runtime, for a buyer who wants the paid-ads role handled without operating the AI layer. Hermes
runs the pipeline on a schedule behind a clean owner surface with approvals and logs; the same
`approval-gate` still holds every edge action. The runtime changes; the directives, the boundary,
and the one-verb-per-skill ownership map do not.

Every tool the system would touch in a live build is named in `context/integrations.md` (Meta,
Apify + Meta Ad Library, Vercel, GoHighLevel, Cal.com, Twilio, Creatify, Meta CAPI). Nothing is
wired here; every skill runs on the staged fixtures, and each named write surface is exactly what
`approval-gate` would hold.

## File map

- `CLAUDE.md`: this file
- `context/business-profile.md`: Apex Roofing, the funnel stages, the fixed cast
- `context/funnel-fixture.md`: the staged numbers and the six leak incidents with owners
- `context/market-fixture.md`: the staged competitor ads (Apify + Meta Ad Library) and the ad-angle research
- `context/integrations.md`: the stack map (which tool each part maps onto; Claude Code / Hermes runtimes)
- `context/decisions-log.md`: the standing rules
- `directives/*.md`: one SOP per skill (11)
- `.claude/skills/*/SKILL.md`: one skill per directive (11)
- `executions/*.py`: the deterministic joins, categorisation, and report writer (3)
- `README.md`: the public overview + the sourcing/citation section
