# Directive: market-research-intake (market-side intake)

## Goal

Study the market. Take the staged competitor ads for Apex Roofing's niche and area, normalise
them into one clean set, and emit **ad-angle research**: which angles the market rewards and which
of them Apex is or is not running. I bring the outside view in and turn it into angle research. I
do not detect Apex's own funnel leaks, I do not draft creative, and I never touch a live account.

I am the market-side counterpart to `ad-page-data-intake`. Where it imports Apex's **own** four
funnel sources (the inside view), I import the **competitor** ad set (the outside view). Both are
read-only intake. Neither diagnoses and neither drafts. This closes a real gap: nothing else in
the system looks at what competitors are advertising.

## Why this stage exists

Every other stage reasons about Apex's own week in isolation. But a creative-refresh task is only
as good as the angle it points at, and the best evidence for which angle to run next is what the
market has already paid to keep live for months. Without this stage, `action-staging` would draft
a creative refresh by guessing an angle. With it, the refresh names a market-proven angle and the
research row behind it. I produce that research; I do not act on it.

## Inputs (staged, market-side)

All staged fixture exports. None is pulled from a live account in this repo.

1. **competitor_ads** (`context/market-fixture.md`) - competitor ads for the roofing / storm-damage
   niche in the NN postcodes. Columns: `cmp_id, advertiser, angle, format, days_running, active`.
   In a live build this is an **Apify** scrape of the public **Meta Ad Library**, read-only.
2. **Apex's own ad angles** (`context/funnel-fixture.md`, ads_export) - so the research can say
   which market angles Apex already runs and which are a gap. Read for comparison only; I do not
   re-diagnose Apex's funnel performance.

## Steps

1. **Load the staged competitor ads as-is.** Read the `competitor_ads` rows into a working set.
   Read only; log into no competitor account and touch no live Ad Library credential.
2. **Normalise to a fixed shape.** `days_running` as an integer, `active` as yes/no, `format`
   case-folded to a known set (`image`, `video`, `carousel`), `angle` kept verbatim. Do not remap
   an angle to a nearest known one.
3. **Rank market angles by durability.** Group by angle theme and read `days_running` as the
   market signal: an angle a competitor has kept live for months is proven; an angle days old is
   unproven. This is ranking evidence, not a verdict on Apex.
4. **Compare against Apex's own angles.** For each durable market angle, record Apex's position:
   already running it, running a weaker framing of it, or not running it at all (an angle gap).
5. **Emit the ad-angle research.** One row per market angle: the market signal, Apex's position,
   and whether it is a gap, a reframe, a refresh candidate, or already aligned. Cite the `cmp_id`
   behind each signal.
6. **Hand off to `action-staging`.** The angle research is an input to creative drafting. I do not
   draft the creative and I do not open a Creatify job; naming and generating the new creative is
   `action-staging`'s draft, held behind `approval-gate`.

## Edge cases

- **An angle only days old** (CMP-4 free drone, 11 days) -> mark it **unproven**, never a gap Apex
  must fill. New spend is not evidence.
- **A market angle Apex already runs well** (insurance-ready reporting, AD-102) -> record "no gap,
  aligned", not a recommendation to change anything.
- **A paused Apex ad on a proven market theme** (AD-112 finance, paused at 0 leads, vs CMP-3
  fixed-price certainty) -> record it as a **reframe** candidate (same theme, better framing),
  and let `action-staging` decide whether to draft it. I do not relaunch a paused ad.
- **A live-account or competitor-login pull is requested** -> refuse. This stage runs on the
  staged Meta Ad Library export only; scraping public Ad Library data is read-only by design.
- **The research corroborates an Apex leak** (the drone angle underqualifies) -> I may note the
  market has not proven that angle either, but detecting Apex's LP-C mismatch stays
  `leak-map-build`'s job. I corroborate; I do not detect.

## Boundary (one verb per skill)

I own **research the market**. That verb is new and it is only mine. Per the `CLAUDE.md`
ownership map:

- I do **not** import Apex's own funnel sources: that is `ad-page-data-intake` (the inside view).
- I do **not** detect Apex's funnel leaks: page mismatch, weak qualification, slow speed-to-lead,
  no-shows, tracking gaps, wasted spend are all `leak-map-build`'s to detect.
- I do **not** draft creative or any response, and I do not open a Creatify job. Naming and
  generating the new angle is `action-staging`'s draft.
- I do **not** hold sends (`approval-gate`), propose rules (`learning-loop`), or write the owner
  report (`next-test-report`).

Worked instance: the market has kept the claim-handling angle (CMP-2) live 141 days and Apex is
not running it. I **research** that gap and cite CMP-2. `action-staging` **drafts** the
creative-refresh task that regenerates the angle in Creatify. `approval-gate` **holds** the
publish. Same finding, three skills, three verbs, no overlap.

## Changelog

- 2026-07-09 - Initial directive. Market-side intake SOP: staged competitor ads (Apify scrape of
  Meta Ad Library) -> normalise -> rank by durability -> compare against Apex's angles -> emit
  ad-angle research to `action-staging`. Boundary fixed to research only; detection, drafting, and
  Creatify generation explicitly disowned. Closes the "nothing studies the market" gap.
