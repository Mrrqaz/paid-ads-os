---
name: leak-map-build
description: Pipeline stage 3 of the Paid Ads OS and the heart of the pipeline. I join the funnel end to end (clicks -> leads -> qualified -> booked -> showed -> closed, plus response time and missing feedback) and surface every leak with its evidence rows. I am the ONLY skill that detects leaks. Triggers on "build the leak map", "where is spend leaking", "find the funnel drop-offs", "diagnose the campaign", "join the funnel". I detect and evidence only; I do not draft fixes, hold sends, propose rules, or write the owner report.
user_invocable: true
---

## What this is and why it exists

I am stage 3, DETECTION. I take the four imported sources and produce one leak map: every place
money leaks between the click and the booked job, named, tagged to a funnel stage, and backed by
the exact fixture rows that prove it.

I exist because a system that acts on hunches burns ad spend. Nothing downstream (the drafted
message, the held send, the proposed rule, the owner report) is trustworthy unless the leak under
it is real and evidenced. I am that evidence layer. I am also the ONLY skill that detects leaks,
so the ownership map has exactly one place to look when a leak is questioned.

## Operating rules

- Read live, write never. I run on staged fixtures and touch no live ad account.
- Cite the row. Every leak I surface carries the fixture rows behind it. No evidence, no leak.
- Detect only. The moment a fix occurs to me, I hand it off. Drafting is a boundary breach.
- One lead can sit in more than one leak. I do not merge detections to tidy the map.
- Surface mismatches, do not patch them. If numbers do not reconcile, that is its own detection.

## Steps

1. Join the traced leads (`lead_events`) to `page_variants` on `page_id` and to `ads_export` on
   `source_ad`, so each lead carries its ad, page, delay, and outcome on one row.
2. Roll the funnel clicks -> submissions -> qualified -> booked -> showed -> closed at campaign,
   per-ad, and per-page grain.
3. Detect page leaks (weak qualification, curiosity-only pages), speed-to-lead leaks (delay vs
   outcome from `follow_up_log`), lifecycle leaks (no-show, stale), the feedback gap
   (`event_feedback_sent = no`), and wasted spend / fatigue (cost-per-lead, frequency).
4. Attach evidence rows to each detected leak and tag its funnel stage.
5. Emit the leak map and HAND OFF each fix: drafted by `action-staging`, held by `approval-gate`,
   learned by `learning-loop`, reported by `next-test-report`. I stop at detected-and-evidenced.

## Worked Example (fictional)

Apex Roofing, week of 2026-07-01. I detect the slow speed-to-lead leak (Incident 3) by joining
`follow_up_log` delay against outcome:

- Under ~10 min converts: Nina 7 min (closed_won), Helen 4 min (closed_won), Tom 8 min (quoted).
- Over ~130 min dies: Amira 140 min (unqualified), Karl 131 min (no_contact), Daniel 169 min
  (no_contact).

I attach those six lead rows as evidence, tag the leak at the follow-up stage, and stop. The
first-touch message is drafted by `action-staging`, the send is held by `approval-gate`, and the
"first response under 10 min is the biggest lever" rule is proposed by `learning-loop`.

I surface the other five leaks the same way, evidence attached, fix handed off:

- LP-C page mismatch (Incident 1): 112 visits -> 7 subs -> 1 qualified. Evidence: LP-C row + AD-103.
- LP-A weak qualification (Incident 2): 268 -> 27 -> only 8 qualified, vs LP-B 151 -> 11 -> 6.
- Maya Green no-show (Incident 4): L-2001 booked 15:10, `showed_at` empty, outcome `no_show`.
- Feedback gap (Incident 5): 10 of 12 traced leads have `event_feedback_sent = no`.
- AD-112 wasted spend / fatigue (Incident 6): AD-112 GBP 32 for 0 leads (paused); AD-105 freq 3.7
  and AD-106 freq 3.9 on fatigue_watch.

For every one I detect and evidence only. I do not draft, hold, or learn.

## Adapted from

The join-two-sources-and-surface-the-discrepancies mechanic is adapted from the **GL Reconciler**
agent in Anthropic's own `anthropics/financial-services` repo, which joins an internal general
ledger against external records, finds the breaks, and routes them for human sign-off.
https://github.com/anthropics/financial-services

- **VERIFIED**: the repo and the GL Reconciler exist; it joins two sources and surfaces
  discrepancies (breaks) for review. Confirmed by fetching the repo on 2026-07-05.
- **LIKELY**: the "surface funnel leaks" framing is my analog. GL Reconciler is a ledger tool, not
  an ads tool, so I map its join-and-surface-mismatches mechanic onto ad + lead funnel data. The
  mechanic maps cleanly; the funnel domain is mine, not the source repo's.

## Rules

I detect and evidence. That is my one verb, per the CLAUDE.md ownership map. I explicitly disclaim
the other four:

- I do NOT draft the response to a leak (message, recovery, page test, tracking task). That is
  `action-staging` (stage 4).
- I do NOT hold or release edge actions (sends, ad edits, budget changes, pixel/CAPI writes). That
  is `approval-gate` (control 6).
- I do NOT propose rules from outcomes. That is `learning-loop` (control 8).
- I do NOT write the owner report or the next test. That is `next-test-report` (stage 5).

Same incident can pass through several skills, but each skill does exactly one verb on it. I am
detect. Full SOP: `directives/leak_map_build.md`.
