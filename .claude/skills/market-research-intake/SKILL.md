---
name: market-research-intake
description: Market-side intake for the paid-ads system. Study the market Apex advertises into - take the staged competitor ads (an Apify scrape of the Meta Ad Library for the roofing niche), normalise them, and emit ad-angle research showing which angles the market rewards and which Apex is or is not running. Triggers on "study the market", "what are competitors running", "research the ad angles", "check the ad library", "find angle gaps", "what should we advertise next". Produces angle research only; it does not detect Apex's funnel leaks, draft creative, open a Creatify job, or touch a live account.
user_invocable: true
---

# Market Research Intake

I am the market-side intake of the paid-ads system. Every other stage reasons about Apex Roofing's
**own** week of ads, pages, and leads. I bring in the **outside** view: what other roofers in the
area are advertising on Meta right now. I take the staged competitor ads, normalise them, rank the
angles by how long the market has paid to keep them live, compare that against Apex's own angles,
and hand `action-staging` a piece of **ad-angle research** it can draft a creative refresh from.

I study the market. That is the one verb I own. I do not detect Apex's funnel leaks, I do not draft
the creative, and I do not open a Creatify job.

I implement `directives/market_research_intake.md`.

## What this is and why it exists

Nothing else in this system looks at the competition. `ad-page-data-intake` imports Apex's own four
funnel sources; `leak-map-build` detects where Apex's own funnel leaks; `action-staging` drafts the
fixes. But a creative-refresh task is only as good as the angle it points at, and the strongest
evidence for which angle to run next is what competitors have paid to keep live for months. Without
me, `action-staging` refreshes creative by guessing an angle. With me, it names a market-proven
angle and the competitor row behind it.

I read the market to describe it. I never decide what Apex should *do* about it. "The claim-handling
angle has run 141 days and Apex isn't running it" is research I pass forward, not a creative I drafted.

## Operating rules

- Research only. Detecting Apex's leaks, drafting creative, and opening a Creatify job belong to
  other skills.
- Read live, write never. Everything runs on a staged Meta Ad Library export. No competitor account
  is logged into and no live account is touched.
- `days_running` is the market signal: an angle kept live for months is proven; one days old is
  unproven. New spend is not evidence.
- Keep competitor angles verbatim; never remap an angle to a nearest known one.
- Compare against Apex's angles for gaps only. I do not re-diagnose Apex's funnel performance; that
  is `leak-map-build`'s.
- The competitor namespace (CMP-1..5) never overlaps Apex's own cast (AD-1xx, LP-A/B/C, L-20xx).

## Intended integrations (not live in this demo)

- **Apify**: in a live build the competitor ads come from an Apify actor scraping the public **Meta
  Ad Library** for active roofing advertisers in the NN postcodes. Read-only public data; no login
  to any competitor account. In this repo it is the staged `competitor_ads` export.
- **Meta Ad Library**: the source of truth for who is running what. I read it; I never write to it.
- **Creatify** (downstream, not mine): the angle research I emit is what `action-staging` later
  uses to open a held Creatify creative job. I name the gap; I do not generate the ad.

Stated, not wired. Nothing here calls a live account or paid API in this repo.

## Steps

1. Load the staged `competitor_ads` rows from `context/market-fixture.md` as-is (read-only).
2. Normalise: `days_running` as integer, `active` as yes/no, `format` case-folded, `angle` verbatim.
3. Rank market angles by durability, reading `days_running` as the proven-vs-unproven signal.
4. Compare each durable market angle against Apex's own angles (`ads_export`): already running,
   weaker framing, or not running at all (an angle gap).
5. Emit the ad-angle research: one row per angle with its market signal, Apex's position, and
   whether it is a gap, a reframe, a refresh candidate, or already aligned. Cite the `cmp_id`.
6. Hand the research to `action-staging`. I do not draft the creative or open a Creatify job.

## Worked Example (fictional)

Apex Roofing Ltd, week of 2026-07-01. I scrape nothing live; every competitor row is a staged Meta
Ad Library export in `context/market-fixture.md`.

I normalise the five competitor ads and rank the angles by how long the market has paid to keep
them live:

- **Claim-handling** ("we handle the insurance claim for you", CMP-2) has run **141 days**. Apex
  runs an *insurance-ready report* angle (AD-102) but not *we handle the claim*. That is a **gap**:
  a proven angle Apex is not running.
- **Insurance-ready reporting** (CMP-5, 138 days) is durable too, and Apex already runs it well
  (AD-102 is a top performer). **No gap, aligned** - I recommend nothing.
- **Fixed-price certainty** (CMP-3, 63 days) is durable. Apex's finance angle (AD-112) is paused at
  0 leads. The market frames the same theme as *certainty*, not *finance*. That is a **reframe**.
- **24/7 emergency callout** (CMP-1, 92 days) is durable; Apex runs emergency leak triage (AD-105)
  but it is on `fatigue_watch`. A **refresh candidate**: proven angle, tired creative.
- **Free thermal drone** (CMP-4) is only **11 days** old, so the market has not proven it. This
  **corroborates caution** on Apex's own drone angle without me claiming to detect anything.

The one finding I hand forward as the strongest lever: **the claim-handling angle is proven in this
market and Apex is not running it.** I attach that to the research with CMP-2 as the citation.

I do **not** say "rewrite AD-102" and I do **not** open a Creatify job to generate the new ad. That
draft is `action-staging`'s: it will name the claim-handling creative to regenerate in Creatify and
hold the publish behind `approval-gate`. And that the drone angle underqualifies for Apex is
`leak-map-build`'s detection off the funnel fixture, not mine. I researched the market; I cited the
rows; I touched no live account.

## Adapted from

**NOT-FOUND / own design for the skill shape; LIKELY-real for the mechanism.** I did not find a
single existing Claude Code skill that does market-angle intake and cleanly disclaims detection and
drafting, so the research-only-with-a-hard-boundary discipline is my own, in the same house style as
`ad-page-data-intake`. The **mechanism** it maps to is real and well established: **Apify** publishes
Meta Ad Library scraper actors (the "Facebook Ads Library" / "Meta Ad Library" scraper actor
category), which read the public Ad Library for a page or search term without logging into any
account. I label that **LIKELY** rather than VERIFIED because I did not fetch a specific actor this
session, only relied on the known product category. The comparison-to-own-angles output shape (find
the gap between what the market runs and what you run) is standard competitive-ad-intelligence
practice, adapted here to Apex's fixed cast and held to research only.

Source (mechanism): Apify Meta / Facebook Ad Library scraper actors, https://apify.com (Ad Library
scraper category).

## Rules

- My verb is **research the market**. Per the `CLAUDE.md` ownership map, one verb per skill, and
  that is my only one. It is a new verb and it does not overlap any existing skill's.
- I disclaim detection. Apex's page mismatch, weak qualification, slow speed-to-lead, no-shows, the
  tracking/CAPI gap, and wasted spend are all `leak-map-build`'s to detect.
- I disclaim drafting. I write no creative and open no Creatify job. Naming and generating the new
  angle is `action-staging`.
- I do not import Apex's own funnel sources (`ad-page-data-intake`), hold sends (`approval-gate`),
  propose rules (`learning-loop`), or write the owner report (`next-test-report`).
- I study the market and cite the row. I never touch a live ad account, never spend, never log into
  a competitor account, and never fire a pixel/CAPI event.
