# Funnel fixture: Apex Roofing, week of 2026-07-01

Fictional demo data. Internally consistent so the skills can reason about real-looking
numbers. Not real ad performance. Every figure here traces to a row an owner could open.

## Campaign totals (the top of the funnel)

One Meta lead campaign, "Storm Response Lead Campaign", one week.

| Metric | Value | Note |
|---|---|---|
| Spend | GBP 971 | across 8 ad angles |
| Impressions | 41,800 | |
| Clicks | 821 | |
| Leads (form fills) | 60 | 45 via landing page + 15 via Meta instant form |
| Qualified | 15 | real owner, real roof issue, in area |
| Booked | 11 | inspection slot on the calendar |
| Showed | 7 | inspection actually happened (64% show rate) |
| Closed won | 2 | job won |
| Cost per lead | GBP 16.18 | 971 / 60 |
| Cost per booked | GBP 88.27 | 971 / 11 |

The 60 leads reconcile: **45 landing-page submissions + 15 Meta instant-form leads = 60.**
The 15 qualified all come off the three landing pages (the page-variant table below).

## Ad-level rows (ads_export)

Columns: `ad_id, angle, campaign, spend_gbp, impressions, clicks, leads, frequency, status, first_touch_source`

| ad_id | angle | spend_gbp | impressions | clicks | leads | freq | status | first_touch |
|---|---|---|---|---|---|---|---|---|
| AD-101 | Storm-damage same-day inspection | 210 | 8,420 | 186 | 18 | 2.6 | active | Landing page |
| AD-102 | Insurance-ready roof report | 175 | 6,100 | 128 | 12 | 2.1 | active | Landing page |
| AD-103 | Free drone roof check | 132 | 6,800 | 118 | 10 | 2.4 | active | Landing page |
| AD-104 | Storm testimonial | 145 | 5,200 | 104 | 9 | 2.2 | active | Meta lead form |
| AD-105 | Emergency leak triage | 72 | 3,180 | 62 | 4 | 3.7 | fatigue_watch | Meta lead form |
| AD-106 | Before/after repair | 95 | 4,600 | 88 | 5 | 3.9 | fatigue_watch | Landing page |
| AD-110 | Seasonal roof check | 110 | 6,210 | 114 | 2 | 2.8 | active | Meta lead form |
| AD-112 | Roof-repair finance angle | 32 | 1,290 | 21 | 0 | 2.5 | paused | Landing page |

Sums: spend **971**, impressions **41,800**, clicks **821**, leads **60**. Landing-page leads
(101+102+103+106+112) = 45. Meta-form leads (104+105+110) = 15.

## Landing-page rows (page_variants)

Columns: `page_id, headline, cta, form_fields, visits, submissions, qualified_leads, note`

| page_id | headline | form_fields | visits | subs | qualified | note |
|---|---|---|---|---|---|---|
| LP-A | Storm-damaged roof? Book a free inspection | name phone postcode issue | 268 | 27 | 8 | Strong click-to-lead but weak qualification |
| LP-B | Insurance-ready roof report in 24 hours | name phone postcode insurer issue | 151 | 11 | 6 | Best qualified rate |
| LP-C | Free drone roof check after heavy rain | name phone postcode | 112 | 7 | 1 | High curiosity, low intent |

Sums: visits **531**, submissions **45**, qualified **15**.

## The 12 traced leads (a labelled sample, followed end to end)

The campaign has 60 leads; these 12 are the ones followed row by row because they illustrate
the leaks. All 12 traced here are landing-page leads, so each has a page. The 15 Meta
instant-form leads are counted in the campaign totals but not traced individually, because a
Meta-form lead has no landing page to follow (its page is `n/a`). Columns: `lead_id, lead_name,
source_ad, page_id, response_delay_min, channel, outcome, event_feedback_sent`.

| lead_id | name | ad | page | delay(min) | channel | outcome | feedback_sent |
|---|---|---|---|---|---|---|---|
| L-2001 | Maya Green | AD-101 | LP-A | 58 | WhatsApp | **no_show** | no |
| L-2002 | Tom Ellis | AD-102 | LP-B | 8 | SMS | quoted | no |
| L-2003 | Amira Patel | AD-103 | LP-C | 140 | SMS | unqualified | no |
| L-2004 | George Hunt | AD-101 | LP-A | 46 | Phone | stale | no |
| L-2005 | Nina Walsh | AD-101 | LP-A | 7 | SMS | **closed_won** | yes |
| L-2006 | Karl Brooks | AD-106 | LP-B | 131 | WhatsApp | no_contact | no |
| L-2007 | Sofia Martin | AD-102 | LP-B | 12 | SMS | quoted | no |
| L-2008 | Daniel Reed | AD-103 | LP-C | 169 | SMS | no_contact | no |
| L-2009 | Leah Morris | AD-101 | LP-A | 21 | Phone | booked | no |
| L-2010 | Oscar Singh | AD-101 | LP-A | 63 | WhatsApp | stale | no |
| L-2011 | Helen Ward | AD-102 | LP-B | 4 | SMS | **closed_won** | yes |
| L-2012 | Ryan Cole | AD-101 | LP-A | 77 | Phone | stale | no |

Pattern to read off it: replies under ~10 minutes convert (Nina 7, Helen 4, Tom 8, Sofia 12);
replies over ~130 minutes die (Amira 140, Karl 131, Daniel 169). Only the two closed_won leads
had their conversion event fed back to the platform (feedback_sent = yes); the other ten did not.

## The fixed cast of leak incidents (each has ONE owner per verb)

This is the collision-prevention core. Every leak is **detected** by exactly one skill,
its response is **drafted** by exactly one skill, the edge action is **held** by exactly one
skill, and the rule is **proposed** by exactly one skill. No skill does two verbs on the same
incident. The ownership map in `CLAUDE.md` is the authority; this table is the worked instance.

### Incident 1: LP-C creative/page mismatch (high curiosity, low intent)
LP-C (drone angle, fed by AD-103) pulls 112 visits but only 7 submissions and **1 qualified**.
Curiosity clicks that do not turn into real jobs.
- **detected** by `leak-map-build` (page-level conversion join)
- **drafted** by `action-staging` (page test: rewrite the LP-C angle toward intent, or unpair AD-103→LP-C)
- **held** by `approval-gate` (the page change / ad edit waits for the owner)
- **proposed** by `learning-loop` (rule: "drone-curiosity angle underqualifies, deprioritise it")

### Incident 2: LP-A weak qualification
LP-A converts clicks to leads well (268→27) but only **8 of 27 qualify**. LP-B, which adds an
`insurer` field, gets the best qualified rate (151→11→6).
- **detected** by `leak-map-build`
- **drafted** by `action-staging` (page test: add the insurer field to LP-A, mirror LP-B)
- **held** by `approval-gate` (the page change waits)
- **proposed** by `learning-loop` (rule: "an insurer field lifts qualified rate, adopt it on high-volume pages")

### Incident 3: slow speed-to-lead
Response delay decides the outcome. Under ~10 min converts; over ~130 min dies (see the traced
table). Amira (140 min), Karl (131 min), and Daniel (169 min) all went cold.
- **detected** by `leak-map-build` (response-time join from the follow-up log)
- **drafted** by `action-staging` (a first-touch speed-to-lead message + a "respond under 5 min" SOP flag)
- **held** by `approval-gate` (the actual send to the lead waits for the owner)
- **proposed** by `learning-loop` (rule: "first response under 10 min is the single biggest lever")

### Incident 4: Maya Green no-show
L-2001 Maya Green qualified, booked a 15:10 slot, then never showed (`showed_at` empty,
outcome `no_show`), and her conversion event was never fed back.
- **detected** by `leak-map-build` (booked-but-not-showed)
- **drafted** by `action-staging` (a no-show recovery message: rebook the inspection)
- **held** by `approval-gate` (the send waits)
- `learning-loop` records the no-show as outcome data, but the recovery message is
  `action-staging`'s and only that skill's. `learning-loop` never drafts the message.

### Incident 5: tracking / CAPI feedback gap
Ten of the twelve traced leads have `event_feedback_sent = no`. Qualified, booked, and no-show
events are not being sent back to Meta, so the platform keeps optimising for cheap form-fills
instead of booked inspections. "Missing feedback" is named in the stage-3 diagram label.
- **detected** by `leak-map-build`
- **drafted** by `action-staging` (a tracking/event task: send qualified + booked + closed events back)
- **held** by `approval-gate` (a pixel/CAPI write is an edge action, explicitly gated)
- **proposed** by `learning-loop` (rule: "feed qualified and booked events, not just leads, so the platform optimises for booked")

### Incident 6 (secondary): wasted spend / creative fatigue
AD-112 (finance angle) spent GBP 32 for **0 leads** and is paused. AD-105 (freq 3.7) and AD-106
(freq 3.9) are on `fatigue_watch`.
- **detected** by `leak-map-build` (cost-per-lead + frequency)
- **drafted** by `action-staging` (creative-refresh task; confirm AD-112 stays paused)
- **held** by `approval-gate` (any budget or ad change waits)

## What the other skills do with this fixture

- `starting-state-check` branches Apex as **existing pipeline leaking after the click** (a
  campaign is already running), not the no-pipeline/setup route.
- `ad-page-data-intake` imports the four staged sources (ads_export, page_variants,
  lead_events, follow_up_log) without touching a live account.
- `next-test-report` assembles the **approved** actions plus the **promoted** learnings into
  the owner report + the next test to run. It reports; it does not detect or learn.
- `funnel-query` answers the owner's plain-English questions ("why didn't LP-C's leads
  qualify?", "which leads went cold?") strictly from these rows, citing the row behind each answer.
- `workbench-provenance` keeps every lead row carrying its source, delay, leak stage,
  recommended action, and gate status, current on every write.
- `cost-and-risk-control` routes the joins as deterministic work (summing spend needs no
  model) and keeps everything on fixtures, no paid APIs.
- `market-research-intake` works off the separate `context/market-fixture.md` (competitor ads),
  not this file. It emits ad-angle research that corroborates the drone-angle caution (Incident 1)
  without claiming the detection, and feeds `action-staging`'s creative-refresh drafts.

## Related

- `context/business-profile.md`: who Apex Roofing is
- `context/decisions-log.md`: the standing rules
- `CLAUDE.md`: the who-owns-what ownership map (the authority for the table above)
