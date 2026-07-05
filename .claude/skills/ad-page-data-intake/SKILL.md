---
name: ad-page-data-intake
description: Pipeline stage 2 of the paid-ads system. Import and normalise the four staged funnel sources (ads_export, page_variants, lead_events, follow_up_log) into clean, id-stable, de-duplicated rows without touching a live ad account. Triggers on "import the ad data", "load the ad export", "take in the page and lead data", "normalise the sources", or "bring the funnel data in". Assigns stable ids, flags rows missing required fields, de-dupes, and passes plain numeric observations downstream. It does not detect leaks and does not draft anything.
user_invocable: true
---

# Ad + Page Data Intake

I am stage 2 of the paid-ads pipeline. Stage 1 (`starting-state-check`) hands me the input list and
the branch. I take the four staged funnel exports, normalise them into one consistent shape, assign
stable ids, flag the rows that are missing required fields, drop exact repeats, and hand a clean
dataset to `leak-map-build` (stage 3). I bring data in. I do not diagnose it.

I implement `directives/ad_page_data_intake.md`.

## What this is and why it exists

The whole pipeline joins clicks to leads to booked to showed to closed. That join only works if the
inputs are clean first. If each downstream stage re-reads raw exports, they drift: one stage reads
`spend_gbp` as a string, another double-counts a forwarded export, a third joins on a `lead_id`
that was never normalised. I remove that risk. I give every row a stable id, a canonical field name
and type, a `needs_field` flag where something required is missing, and a de-duplicated set, then I
hand over one dataset. Every stage after me reads from that single dataset instead of the loose
files.

I read shapes and numbers to make them consistent. I never decide what a number *means*. A low
submission rate is a figure I pass forward, not a leak I found.

## Operating rules

- Import and normalise only. Detection, categorisation, and drafting belong to other skills.
- Read live, write never. Everything runs on staged fixture exports. No live ad account is touched.
- Normalise to a fixed schema: money as GBP 2dp, counts as integers, timing as integer minutes,
  booleans as yes/no, enums case-folded but never remapped to a nearest known value.
- Preserve source ids (`ad_id`, `page_id`, `lead_id`); assign a stable id where one is missing.
- Flag, do not guess. A row missing a required field is flagged and passed through, never fabricated.
- Row-level dedup only. Drop an exact repeat row; never merge two distinct rows or collapse rows
  that merely share a value.
- Deterministic and idempotent. Same exports in, same normalised dataset out, same ids.

## Intended integrations (not live in this demo)

In a live build I would read ad-level rows from the Meta Marketing API (or a Google Ads export),
page rows from the site analytics / form backend, lead events from the CRM, and the follow-up log
from the messaging tool. The normalised schema does not change; only the source of the export does,
from a staged file to a connected read. None of these connections is wired in this repo, and none
is a write: I only ever read.

## Steps

1. Load the four staged sources (ads_export, page_variants, lead_events, follow_up_log) as-is.
2. Normalise each source's columns to the canonical field names and types.
3. Assign stable ids; preserve source ids, mint one where missing. Idempotent.
4. Flag rows missing a required field (`needs_field`), unknown enums (`unknown_enum`), orphan
   cross-source keys (`orphan_key`), and sum mismatches (`sum_mismatch`). Keep every flagged row.
5. De-duplicate at the row level; drop exact repeats and record the drop count.
6. Attach any worthwhile figure as a plain numeric observation (a number, no cause, no fix).
7. Hand the normalised, id-stable, de-duplicated dataset plus the flag list to `leak-map-build`.

## Worked Example (fictional)

Apex Roofing Ltd, "Storm Response Lead Campaign", week of 2026-07-01. Stage 1 branched them as an
existing pipeline leaking after the click. I import their four staged exports. Nothing is pulled
from Meta live; every file is a sanitized export.

I normalise the columns to one shape:

- **ads_export** - 8 ad rows. I read `ad_id`, `spend_gbp`, `clicks`, `leads`, `frequency`,
  `status`. I coerce `spend_gbp` to GBP 2dp and the counts to integers. AD-101 posts spend 210,
  clicks 186, leads 18; AD-112 posts spend 32, leads 0, status `paused`. The column sums come to
  spend 971, clicks 821, leads 60, which matches the campaign-total sheet, so no `sum_mismatch`.
- **page_variants** - 3 page rows (LP-A, LP-B, LP-C). I read `visits`, `submissions`,
  `qualified_leads`. LP-A: 268 / 27 / 8. LP-B: 151 / 11 / 6. LP-C: 112 / 7 / 1.
- **lead_events** - the 12 traced leads. I read `lead_id`, `source_ad`, `page_id`, `outcome`,
  `event_feedback_sent`. I case-fold outcomes (`no_show`, `closed_won`, `quoted`, `stale`, ...)
  without inventing new ones, and normalise `event_feedback_sent` to yes/no.
- **follow_up_log** - the response timing. I read `delay_minutes` per lead as an integer and align
  it to `response_delay_min` on the matching lead row (Maya Green 58, Helen Ward 4, Daniel Reed 169).

I assign / preserve stable ids (AD-1xx, LP-A/B/C, L-20xx), drop no rows this week because no exact
repeat export arrived, and hand `leak-map-build` a clean, id-stable dataset.

One observation I pass forward, deliberately as data only: **LP-C shows 7 submissions from 112
visits and 1 qualified.** I attach that ratio to the LP-C row as a numeric observation. I do **not**
say the drone angle underqualifies, I do **not** call it a page/creative mismatch, and I do **not**
recommend rewriting or unpairing it. Detecting that leak (Incident 1) is `leak-map-build`'s job;
drafting the page test is `action-staging`'s. I only made sure the number is clean and travels.

Confirmed: no live account was touched. Every figure above came from a staged export, read-only.

## Adapted from

**VERIFIED.** `lyndonkl/claude` on GitHub (https://github.com/lyndonkl/claude, author lyndonkl,
roughly 129 stars when I checked this session, counts drift). I fetched it and confirmed it is a
broad Claude Code skills/agents library whose finance domain pack runs a "PDF -> reconciled,
deduplicated, categorized JSON store" intake flow. I reused two patterns and nothing more:

1. The **classify-and-normalise-into-one-manifest-before-anything-downstream-reads** shape from its
   household-finance intake flow, applied here to the four funnel sources.
2. Its **dedup discipline that preserves legitimate repeats**: that is exactly why my dedup is
   strictly row-level (exact-repeat exports only) and never collapses two distinct leads that share
   an ad or a page. Judging whether two rows describe the same real thing is a downstream call.

I did **not** reuse its field-extraction-with-confidence or its categorisation pieces: those map to
`leak-map-build` and `action-staging`, different skills I do not own. (The sibling `ai-bookkeeper`
repo cites the same project for its stage-1 `source-intake`; this is the paid-ads analogue, verified
independently this session.)

## Rules

- My verb is **import / normalise**. Per the `CLAUDE.md` ownership map, one verb per skill per
  incident, and that is my only one.
- I disclaim detection. I do not find leaks, diagnose them, or categorise outcomes into leak types.
  Page mismatch, weak qualification, slow speed-to-lead, no-shows, the tracking/CAPI gap, and wasted
  spend are all `leak-map-build`'s to detect (stage 3).
- I disclaim drafting. I write no speed-to-lead message, no-show recovery, page test, or tracking
  task. That is `action-staging` (stage 4).
- I do not hold sends (`approval-gate`), propose rules (`learning-loop`), or write the owner report
  (`next-test-report`).
- I bring data in; I do not detect leaks or draft fixes. I never touch a live ad account, never
  spend, never edit an ad, never fire a pixel/CAPI event, and never message a lead.
