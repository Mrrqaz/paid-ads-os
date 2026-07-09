# Business profile: Apex Roofing Ltd (fictional demo advertiser)

Everything here is fictional demo data. It exists so the skills in this repo have a
concrete business to reason about. It is not a real client and not real ad performance.

## The business

- **Name:** Apex Roofing Ltd
- **What they do:** local roofing and storm-damage repair, Northampton, UK (NN postcodes)
- **The offer they advertise:** a free storm-damage roof inspection (inspection plus a
  repair estimate)
- **Currency:** GBP
- **Reporting window in this fixture:** the week of 2026-07-01 (one campaign reporting run)
- **Owner:** the roofing-company owner is the single approver. Nothing that touches money,
  a live ad account, an external send, or a tracking pixel goes out without the owner's yes.

## The paid channel

- **Platform:** Meta (Facebook/Instagram) lead campaign
- **Campaign:** "Storm Response Lead Campaign"
- **Two lead paths:** some leads fill Meta's instant lead form (first touch = "Meta lead
  form"); others click through to a landing page and submit there (first touch = "Landing
  page"). The total lead count is the sum of both paths.
- **Creatives:** a set of ad angles (storm-damage same-day, emergency leak triage, free
  drone check, roof-repair finance angle, and so on), each with its own spend, clicks, and
  lead count.
- **Landing pages:** three variants under test, LP-A / LP-B / LP-C, each with a different
  headline, CTA, and set of form fields.
- **Where the record lives (intended stack, not wired):** landing pages on **Vercel**, lead
  records in **GoHighLevel** (the CRM system of record), inspection bookings and the
  showed/no-show status on **Cal.com**, speed-to-lead and no-show messages over **Twilio**,
  creative in **Creatify**, and conversion feedback to **Meta CAPI**. Full map:
  `context/integrations.md`. Every one of these is staged in this repo; nothing is live.

## Chart of the funnel (the stages every number rolls up through)

`spend → impressions → clicks → leads (form fills) → qualified → booked → showed → closed`

- **Qualified** = the lead is a real property owner in the service area with a genuine roof
  issue, not a tyre-kicker.
- **Booked** = an inspection slot is on the calendar.
- **Showed** = the inspection actually happened.
- **Closed** = the job was won.
- A lead that qualifies but never books is **stale**. A lead that books but never shows is a
  **no-show**. A lead that never replies is **no-contact**.

## The fixed cast (do not invent new named entities beyond these)

**Ad angles:** AD-101 storm-damage same-day, AD-103 free drone check, AD-105 emergency leak
triage, AD-112 roof-repair finance angle (plus the other AD-1xx rows in the fixture).

**Landing pages:** LP-A (high-volume, thin form), LP-B (best-qualified, insurer field),
LP-C (drone curiosity angle, thin intent).

**The 12 traced leads** (a labelled sample that illustrates the leaks; the campaign has more
leads than these, but these are the ones followed end to end): Maya Green (L-2001, the
no-show), Tom Ellis, Amira Patel, George Hunt, Nina Walsh (L-2005, closed won), Karl Brooks,
Sofia Martin, Daniel Reed, Leah Morris, Oscar Singh, Helen Ward (L-2011, closed won), Ryan Cole.

All lead contact details in the fixture are synthetic: `example.test` email addresses,
Ofcom-reserved `07700 900xxx` mobile numbers, and a `01604 555 018` (555 fictional) office
line. They are safe placeholders, not real people.

## A note on Apex Roofing across the repos

Apex Roofing also appears as a one-line contractor bill in the sibling `ai-bookkeeper-os`
repo (a roofer Oakline Lettings pays for a repair). That is deliberate shared-universe
continuity, not a mix-up: one plausible roofing firm both advertises for its own leads (this
repo) and does subcontract repair work for other businesses (the bookkeeper repo). The two
repos are self-contained; the shared name is a small continuity thread across the portfolio,
nothing more.

## Related

- `context/funnel-fixture.md`: the actual staged numbers and the leak incidents
- `context/decisions-log.md`: the standing rules the system operates under
- `CLAUDE.md`: the system shape and the who-owns-what ownership map
