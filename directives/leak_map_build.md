# Directive: leak-map-build

Pipeline stage 3 of the Paid Ads OS, and the heart of the pipeline. I own DETECTION and nothing
else. I join the funnel end to end and surface every leak with the evidence rows behind it. I do
not draft the fix, hold the send, propose the rule, or write the owner report.

## Goal

Turn the four imported sources into one leak map: for each place money leaks between the click
and the booked job, name the leak, attach its evidence rows, and tag which stage of the funnel it
sits in. I detect and evidence; I hand every fix off to the skill that owns that verb.

The funnel I reconcile: clicks -> leads -> qualified -> booked -> showed -> closed, plus two
cross-cuts that decide outcomes, response time (speed-to-lead) and missing platform feedback.

## Inputs

Handed to me by `ad-page-data-intake` (stage 2), already normalised, on staged fixtures only:

- `ads_export`: ad-level spend, impressions, clicks, leads, frequency, status.
- `page_variants`: per-page visits, submissions, qualified_leads.
- `lead_events`: the traced leads with source_ad, page_id, outcome, feedback flag.
- `follow_up_log`: per-lead response_delay_min and channel.

I read these live and write nothing back to any live account. Provenance for each row is held by
`workbench-provenance`, not by me.

## Steps

1. Join `lead_events` to `page_variants` on `page_id` and to `ads_export` on `source_ad`, so each
   traced lead carries its ad, its page, its delay, and its outcome on one row.
2. Roll the funnel: clicks -> submissions -> qualified -> booked -> showed -> closed, at the
   campaign, per-ad, and per-page grain.
3. Detect page-level leaks: any page whose click-to-lead is fine but qualified rate is weak
   (LP-A), or whose visits do not convert at all (LP-C). Attach the page row as evidence.
4. Detect the speed-to-lead leak: join `follow_up_log` delay against outcome and surface the
   split (fast replies convert, slow replies die). Attach the per-lead delay rows as evidence.
5. Detect lifecycle leaks: booked-but-not-showed (the no-show) and stale/no-contact leads.
   Attach the lead row (empty `showed_at`, outcome `no_show`) as evidence.
6. Detect the feedback gap: count leads with `event_feedback_sent = no` at qualified/booked/
   no-show. Attach the count and the rows.
7. Detect wasted spend and fatigue: cost-per-lead outliers and frequency thresholds from
   `ads_export`. Attach the ad rows.
8. Emit the leak map: one entry per leak, each with a plain-English name, the funnel stage, and
   the evidence rows. For each, HAND OFF, the fix is drafted by `action-staging`, held by
   `approval-gate`, learned by `learning-loop`, and reported by `next-test-report`. I stop at
   detected-and-evidenced.

## Edge cases

- A leak with thin evidence (one or two rows): I surface it, labelled low-confidence, and let the
  owner decide. I never invent rows to strengthen it, and I never suppress it.
- Two leaks share the same lead (Maya Green is both a no-show and a feedback gap): I record both
  detections against her row without merging them. One lead can sit in more than one leak.
- Numbers that do not reconcile (submissions do not sum to leads): I flag the discrepancy as its
  own detection rather than silently patching it. Surfacing the mismatch is the job.
- A tempting fix occurs to me while detecting (rewrite LP-C, message Amira): I do NOT write it. I
  attach the evidence and hand the fix to `action-staging`. Drafting here is a boundary breach.

## Boundary (detect only)

I detect and evidence. That is my one verb, per the CLAUDE.md ownership map ("detect -> one owner
-> leak-map-build").

- I do NOT draft the response to any leak. The speed-to-lead message, the no-show recovery, the
  page test, the tracking task are all `action-staging` (stage 4).
- I do NOT hold or release any edge action. Sends, ad edits, budget changes, and pixel/CAPI
  writes wait behind `approval-gate` (control 6).
- I do NOT propose a rule. "First response under 10 min is the biggest lever" is a `learning-loop`
  proposal (control 8), not my output.
- I do NOT write the owner report or the next test. That is `next-test-report` (stage 5).

## Worked example (fictional, Apex Roofing)

I detect the slow speed-to-lead leak (Incident 3). I join `follow_up_log` delay against outcome:
replies under ~10 min convert (Nina 7 min closed_won, Helen 4 min closed_won, Tom 8 min quoted),
and replies over ~130 min die (Amira 140 min unqualified, Karl 131 min no_contact, Daniel 169 min
no_contact). I attach those six lead rows as the evidence and mark the leak at the follow-up
stage. Then I stop: the first-touch message is drafted by `action-staging`, the send to the lead
is held by `approval-gate`, and the "under 10 min is the biggest lever" rule is proposed by
`learning-loop`. I do not draft, hold, or learn.

I surface the other five leaks the same way, evidence attached, fix handed off:

- LP-C creative/page mismatch (Incident 1): 112 visits -> 7 submissions -> 1 qualified. Evidence:
  the LP-C page row plus its AD-103 pairing.
- LP-A weak qualification (Incident 2): 268 -> 27 leads but only 8 qualified, against LP-B's
  151 -> 11 -> 6 with its insurer field. Evidence: the LP-A and LP-B page rows.
- Maya Green no-show (Incident 4): L-2001 qualified and booked a 15:10 slot, `showed_at` empty,
  outcome `no_show`. Evidence: her lead row.
- Tracking/CAPI feedback gap (Incident 5): 10 of the 12 traced leads have
  `event_feedback_sent = no`; only the two closed_won had events fed back. Evidence: the ten rows.
- AD-112 wasted spend and fatigue (Incident 6): AD-112 spent GBP 32 for 0 leads and is paused;
  AD-105 (freq 3.7) and AD-106 (freq 3.9) sit on fatigue_watch. Evidence: those ad rows.

For every one of these I detect and evidence only. The fix is drafted by `action-staging`, held by
`approval-gate`, learned by `learning-loop`, and reported by `next-test-report`.

## Adapted from

The join-two-sources-and-surface-the-discrepancies mechanic is adapted from the **GL Reconciler**
agent in Anthropic's own `anthropics/financial-services` repo, which joins an internal general
ledger against external records, finds the breaks, traces root cause, and routes them for human
sign-off. https://github.com/anthropics/financial-services

- **VERIFIED**: the repo exists and the GL Reconciler joins two sources and surfaces
  discrepancies (breaks) for review. Confirmed by fetching the repo on 2026-07-05.
- **LIKELY**: the "surface funnel leaks" framing is my analog. GL Reconciler is a finance/ledger
  tool, not an ads tool, so I am mapping its join-and-surface-mismatches mechanic onto ad + lead
  funnel data, not claiming it does funnel detection. The mechanic maps cleanly; the domain is mine.

## Changelog

- 2026-07-05: Initial SOP. Stage 3 detect-and-evidence only, per the CLAUDE.md ownership map
  ("detect -> leak-map-build -> owns finding every leak and attaching its evidence; does NOT
  draft fixes, hold sends, propose rules"). Citation labelled VERIFIED/LIKELY.
