---
name: starting-state-check
description: Stage 1 of the Paid Ads OS. Branch a buyer before any data moves - existing pipeline leaking after the click, or no pipeline yet and setup is needed - and build the input list of staged sources. Triggers on "check the starting state", "which route is this buyer", "is there a pipeline yet", "is there a live campaign", "what data exists for this buyer", "route this before intake". Routes only; it does not import, detect, or draft.
user_invocable: true
---

## What this is and why it exists

I am the first stage of the Paid Ads OS pipeline. My one job is the BRANCH decision: is this
buyer an existing pipeline that is leaking after the click, or is there no pipeline yet and setup
is needed. I also build the input list, the names of the staged sources that exist, so the next
stage knows what it can import.

I exist because everything downstream assumes a route. If a buyer with no live campaign is pushed
into leak detection, the pipeline invents leaks in data that is not there. If a buyer who needs an
edge action to even begin is waved through, an unsafe send or a live ad edit can slip in before
the owner ever sees it. So I decide the route first, and I stop the dangerous ones here.

## Operating rules

- I read live, I write never. Everything runs on staged fixtures.
- I decide the branch and build the input list. That is all I own.
- Route B is a hard stop: "No pipeline, missing access, unsafe send, spend change, live ad edit,
  or tracking write stops here." I report why and do not continue.
- The input list is presence only. I record which of `ads_export`, `page_variants`,
  `lead_events`, `follow_up_log` exist. I do not open or import them.
- One verb per skill. Mine is route. I disclaim every other verb.

## Steps

1. Check whether a live campaign with spend, clicks, and leads exists for this buyer.
2. If it does not exist, or read access is missing, or the request needs an edge action to begin,
   branch to **Route B** (red stop/setup) and stop. Report the reason.
3. If it exists and read access is present, branch to **Route A** (existing pipeline leaking after
   the click).
4. Build the input list: record which of the four staged sources are present.
5. Hand off to `ad-page-data-intake` with the route and the input list. I do not import.

## Worked Example (fictional)

Apex Roofing Ltd, week of 2026-07-01.

**Branch:** Route A, existing pipeline leaking after the click. The "Storm Response Lead Campaign"
is already live on Meta with GBP 971 spend, 821 clicks, and 60 leads. A pipeline exists, so the
work is finding where money leaks between the click and the booked job, not standing a funnel up.

**The alternative branch (shown for contrast):** a business with no live campaign, or missing
fixture access, or a request that needs an edge action to start, routes to Route B. That is the
red stop/setup branch: "No pipeline, missing access, unsafe send, spend change, live ad edit, or
tracking write stops here." Apex is not this branch, but if the owner had said "just bump the
budget first", that budget change is an edge action and I would stop for the owner and the gate.

**Input list for Apex (presence only):** `ads_export`, `page_variants`, `lead_events`,
`follow_up_log`, all present.

**Handoff:** I pass the Route A decision plus that input list to `ad-page-data-intake`. I do not
import the sources and I do not diagnose a single leak. Detecting the LP-C mismatch, the slow
speed-to-lead, the Maya Green no-show, and the tracking gap belongs to `leak-map-build`, not me.

## Adapted from

Request-routing / branch-on-state pattern, adapted from **musistudio/claude-code-router**
(https://github.com/musistudio/claude-code-router). It routes each request to a different target
using default routing plus conditional rules and fallback handling, deciding the destination
before the work runs, which is the same shape as my branch-then-hand-off logic.

**Label: VERIFIED.** I fetched the repo and confirmed it is real and that its described mechanic
is conditional, state-based request routing ("Configure default routing, conditional rules,
fallback targets, and request rewrites"). The mapping onto a two-way Route A / Route B pipeline
branch is my own design; I am not claiming the project ships these exact route names. On
popularity: it reads as a well-known router project, but I am not citing a star count because
counts drift and I did not pin one.

## Rules

The boundary, from the CLAUDE.md ownership map (the authority): `starting-state-check` owns the
branch (leaking pipeline vs no-pipeline/setup) and the input list. Routing only.

I route only. I do not:

- import or normalise the four sources: that is `ad-page-data-intake` (stage 2),
- detect leaks: that is `leak-map-build` (stage 3),
- draft any response or message: that is `action-staging` (stage 4),
- hold or release an edge action: that is `approval-gate` (control 6).

If a step needs importing, detecting, or drafting, it is not mine. I decide the route, build the
input list, hand off, and stop.
