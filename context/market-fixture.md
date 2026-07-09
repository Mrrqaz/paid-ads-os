# Market fixture: the competitor ad set Apex is studied against (fictional)

Fictional demo data, the market-side companion to `context/funnel-fixture.md`. Where the funnel
fixture is Apex Roofing's **own** week of ads, pages, and leads, this file is the **outside**
view: what other Northampton roofers are running on Meta right now. It exists so
`market-research-intake` has real-looking competitor ads to study, and so its ad-angle research
cites a row an owner could open.

Nothing here is a live pull. In this repo it is a staged export. In a live build it would be an
**Apify** scrape of the public **Meta Ad Library** for the roofing / storm-damage niche in the
NN postcodes. No competitor account is logged into and no live account is touched.

## The staged competitor ads (`competitor_ads`)

Sourced (in a live build) by an Apify actor reading the Meta Ad Library for active roofing
advertisers in the service area. Columns: `cmp_id, advertiser, angle, format, days_running,
active`. `days_running` is the market-side signal: an angle a competitor has paid to keep live
for months is one the market rewards; an angle only days old is unproven.

| cmp_id | advertiser | angle | format | days_running | active |
|---|---|---|---|---|---|
| CMP-1 | Northants Roofing Co | 24/7 emergency storm callout | video | 92 | yes |
| CMP-2 | StormShield Roofing | We handle the insurance claim for you | image | 141 | yes |
| CMP-3 | Rapid Roof Repairs | Fixed-price quote, no surprises | carousel | 63 | yes |
| CMP-4 | County Roof Care | Free thermal drone survey | video | 11 | yes |
| CMP-5 | StormShield Roofing | Insurance-ready roof report in 24h | image | 138 | yes |

Read off it: the two angles competitors have paid to keep live longest are **claim-handling**
(CMP-2, 141 days) and **insurance-ready reporting** (CMP-5, 138 days). **Fixed-price certainty**
(CMP-3, 63 days) and **24/7 emergency** (CMP-1, 92 days) are durable too. The **free-drone** angle
(CMP-4) is only 11 days old, so the market has not yet proven it works.

## The ad-angle research output (what this fixture produces)

`market-research-intake` normalises the rows above and emits **ad-angle research**: which angles
the market rewards, and which of them Apex is or is not running. It is research, not a diagnosis
of Apex's funnel and not a drafted creative.

| market angle | market signal | Apex's position today | angle gap? |
|---|---|---|---|
| Claim-handling ("we handle the claim") | Durable (CMP-2, 141d) | Apex runs "insurance-ready report" (AD-102) but not "we handle the claim" | **Gap** — a proven angle Apex is not running |
| Insurance-ready reporting | Durable (CMP-5, 138d) | Apex already runs it (AD-102, a top performer) | No gap — Apex is aligned with the market |
| Fixed-price / cost certainty | Durable (CMP-3, 63d) | Apex's finance angle (AD-112) is paused at 0 leads; market frames it as *certainty*, not *finance* | **Reframe** — same theme, better framing exists |
| 24/7 emergency callout | Durable (CMP-1, 92d) | Apex runs emergency leak triage (AD-105) but it is on `fatigue_watch` | Refresh candidate — proven angle, tired creative |
| Free thermal drone | Unproven (CMP-4, 11d) | Apex runs the drone angle (AD-103 -> LP-C) and it underqualifies | Corroborates caution — market has not proven it either |

## How the research is used (and by whom)

- `market-research-intake` produces this angle research and **hands it to `action-staging`** as an
  input, so that when `action-staging` drafts a creative-refresh task it can name a specific,
  market-proven angle to regenerate in Creatify (for example the claim-handling gap) instead of
  guessing.
- It does **not** detect Apex's funnel leaks. That LP-C underqualifies is `leak-map-build`'s
  detection off `context/funnel-fixture.md`. This fixture only shows the market has not proven the
  drone angle either, which corroborates the caution without claiming the detection.
- It does **not** draft the creative. Naming the new angle to run and generating it in Creatify is
  `action-staging`'s draft, held behind `approval-gate` like every other edge action.

## Related

- `context/funnel-fixture.md`: Apex's own week of ads, pages, and leads (the inside view)
- `context/business-profile.md`: who Apex Roofing is
- `context/integrations.md`: where each tool sits in the stack (Apify + Meta Ad Library here)
- `CLAUDE.md`: the who-owns-what ownership map
