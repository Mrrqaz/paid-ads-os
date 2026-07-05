# Directive: starting-state-check

Pipeline stage 1 of the Paid Ads OS. I own the BRANCH decision and the input list. Nothing else.

## Goal

Decide which route a buyer is on before any data moves:

- **Route A: existing pipeline leaking after the click.** A Meta campaign is already live with
  spend, clicks, and leads. The work is finding where money leaks between the click and the
  booked job. This route continues into the pipeline.
- **Route B: no pipeline yet, setup needed.** No live campaign, or missing access, or a request
  that would require an unsafe edge action to even start. This route stops here at the red
  stop/setup branch: "No pipeline, missing access, unsafe send, spend change, live ad edit, or
  tracking write stops here." It does not continue into intake.

I also build the input list: the names of the staged sources that exist for this buyer, so the
next stage knows what to import. I do not import them, I only list them.

## Inputs

- A signal of whether a live campaign exists (staged ads export present, or explicit "no campaign yet").
- The set of staged source files available for this buyer, checked by presence only:
  `ads_export`, `page_variants`, `lead_events`, `follow_up_log`.
- The access/safety context: is read access to the staged fixtures present, and is anything being
  asked that would need a live send, a spend change, a live ad edit, or a tracking write.

## Steps

1. Check whether a live campaign with spend, clicks, and leads exists for this buyer.
2. If it does not exist, or access is missing, or the request needs an edge action to begin,
   branch to **Route B** (red stop/setup) and stop. Report why, do not continue.
3. If it exists and read access is present, branch to **Route A** (existing pipeline leaking
   after the click).
4. Build the input list: record which of the four staged sources are present for this buyer.
5. Hand off to `ad-page-data-intake` with the route decision and the input list. Do not import.

## Edge cases

- Some sources present, some missing: still Route A if a live campaign exists, but the input list
  honestly marks which sources are absent so intake does not assume all four.
- Campaign exists but read access to the fixtures is not granted: Route B (missing access), stop.
- Buyer asks to "just fix the ad" or "change the budget" at this stage: that is an edge action,
  not a branch. Route B stop/setup, held for the owner and the gate, never actioned here.
- No campaign at all: Route B setup. There is nothing to leak-map yet.

## Boundary (routes only)

I route only. I decide the branch and build the input list, then hand off.

- I do NOT import or normalise the sources. That is `ad-page-data-intake` (stage 2).
- I do NOT detect leaks. That is `leak-map-build` (stage 3).
- I do NOT draft or send anything. Drafting is `action-staging` (stage 4); holding edge actions
  is `approval-gate` (control 6).

Worked branch for the fixed cast: Apex Roofing branches **Route A**, existing pipeline leaking
after the click, because the "Storm Response Lead Campaign" is already live with GBP 971 spend,
821 clicks, and 60 leads. Its input list is `ads_export`, `page_variants`, `lead_events`,
`follow_up_log`, all present. I hand that to `ad-page-data-intake`. I do not import it and I do
not diagnose the leaks.

## Changelog

- 2026-07-05: Initial SOP. Stage 1 branch-and-input-list only, per the CLAUDE.md ownership map
  ("starting-state-check owns the branch and the input list. Routing only.").
