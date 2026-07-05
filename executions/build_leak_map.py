"""build_leak_map.py -- the deterministic funnel join under `leak-map-build`.

This is the detect engine. It joins the staged ad, page, and lead rows
(clicks -> leads -> qualified -> booked -> showed -> closed), computes the
campaign economics, the per-page conversion, and the speed-to-lead split,
and prints every leak it finds with its evidence.

Boundary: it DETECTS and prints leaks only. It does not draft a fix, hold a
send, propose a rule, or touch any live account. All data is inline fixture
data from context/funnel-fixture.md (Apex Roofing, week of 2026-07-01).

Run: python build_leak_map.py  (stock interpreter, no external packages)
"""

from decimal import Decimal, ROUND_HALF_UP

# Money uses Decimal so pounds and pence never drift through float rounding.
TWO_DP = Decimal("0.01")


def gbp(value):
    """Format a Decimal as a GBP string rounded to 2 dp."""
    return "GBP " + str(value.quantize(TWO_DP, rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------------------
# Fixture: 8 ad rows (ads_export).
# Columns: ad_id, angle, spend_gbp, impressions, clicks, leads, freq, status, first_touch
# ---------------------------------------------------------------------------
ADS = [
    {"ad_id": "AD-101", "angle": "Storm-damage same-day inspection", "spend": Decimal("210"), "impressions": 8420, "clicks": 186, "leads": 18, "freq": Decimal("2.6"), "status": "active", "first_touch": "Landing page"},
    {"ad_id": "AD-102", "angle": "Insurance-ready roof report", "spend": Decimal("175"), "impressions": 6100, "clicks": 128, "leads": 12, "freq": Decimal("2.1"), "status": "active", "first_touch": "Landing page"},
    {"ad_id": "AD-103", "angle": "Free drone roof check", "spend": Decimal("132"), "impressions": 6800, "clicks": 118, "leads": 10, "freq": Decimal("2.4"), "status": "active", "first_touch": "Landing page"},
    {"ad_id": "AD-104", "angle": "Storm testimonial", "spend": Decimal("145"), "impressions": 5200, "clicks": 104, "leads": 9, "freq": Decimal("2.2"), "status": "active", "first_touch": "Meta lead form"},
    {"ad_id": "AD-105", "angle": "Emergency leak triage", "spend": Decimal("72"), "impressions": 3180, "clicks": 62, "leads": 4, "freq": Decimal("3.7"), "status": "fatigue_watch", "first_touch": "Meta lead form"},
    {"ad_id": "AD-106", "angle": "Before/after repair", "spend": Decimal("95"), "impressions": 4600, "clicks": 88, "leads": 5, "freq": Decimal("3.9"), "status": "fatigue_watch", "first_touch": "Landing page"},
    {"ad_id": "AD-110", "angle": "Seasonal roof check", "spend": Decimal("110"), "impressions": 6210, "clicks": 114, "leads": 2, "freq": Decimal("2.8"), "status": "active", "first_touch": "Meta lead form"},
    {"ad_id": "AD-112", "angle": "Roof-repair finance angle", "spend": Decimal("32"), "impressions": 1290, "clicks": 21, "leads": 0, "freq": Decimal("2.5"), "status": "paused", "first_touch": "Landing page"},
]

# ---------------------------------------------------------------------------
# Fixture: 3 landing-page rows (page_variants).
# Columns: page_id, headline, visits, subs, qualified, note
# ---------------------------------------------------------------------------
PAGES = [
    {"page_id": "LP-A", "headline": "Storm-damaged roof? Book a free inspection", "visits": 268, "subs": 27, "qualified": 8, "note": "Strong click-to-lead but weak qualification"},
    {"page_id": "LP-B", "headline": "Insurance-ready roof report in 24 hours", "visits": 151, "subs": 11, "qualified": 6, "note": "Best qualified rate"},
    {"page_id": "LP-C", "headline": "Free drone roof check after heavy rain", "visits": 112, "subs": 7, "qualified": 1, "note": "High curiosity, low intent"},
]

# ---------------------------------------------------------------------------
# Fixture: the 12 traced leads followed end to end.
# Columns: lead_id, name, ad, page, delay_min, channel, outcome, feedback_sent
# ---------------------------------------------------------------------------
LEADS = [
    {"lead_id": "L-2001", "name": "Maya Green", "ad": "AD-101", "page": "LP-A", "delay_min": 58, "channel": "WhatsApp", "outcome": "no_show", "feedback_sent": False},
    {"lead_id": "L-2002", "name": "Tom Ellis", "ad": "AD-102", "page": "LP-B", "delay_min": 8, "channel": "SMS", "outcome": "quoted", "feedback_sent": False},
    {"lead_id": "L-2003", "name": "Amira Patel", "ad": "AD-103", "page": "LP-C", "delay_min": 140, "channel": "SMS", "outcome": "unqualified", "feedback_sent": False},
    {"lead_id": "L-2004", "name": "George Hunt", "ad": "AD-101", "page": "LP-A", "delay_min": 46, "channel": "Phone", "outcome": "stale", "feedback_sent": False},
    {"lead_id": "L-2005", "name": "Nina Walsh", "ad": "AD-101", "page": "LP-A", "delay_min": 7, "channel": "SMS", "outcome": "closed_won", "feedback_sent": True},
    {"lead_id": "L-2006", "name": "Karl Brooks", "ad": "AD-106", "page": "LP-B", "delay_min": 131, "channel": "WhatsApp", "outcome": "no_contact", "feedback_sent": False},
    {"lead_id": "L-2007", "name": "Sofia Martin", "ad": "AD-102", "page": "LP-B", "delay_min": 12, "channel": "SMS", "outcome": "quoted", "feedback_sent": False},
    {"lead_id": "L-2008", "name": "Daniel Reed", "ad": "AD-103", "page": "LP-C", "delay_min": 169, "channel": "SMS", "outcome": "no_contact", "feedback_sent": False},
    {"lead_id": "L-2009", "name": "Leah Morris", "ad": "AD-101", "page": "LP-A", "delay_min": 21, "channel": "Phone", "outcome": "booked", "feedback_sent": False},
    {"lead_id": "L-2010", "name": "Oscar Singh", "ad": "AD-101", "page": "LP-A", "delay_min": 63, "channel": "WhatsApp", "outcome": "stale", "feedback_sent": False},
    {"lead_id": "L-2011", "name": "Helen Ward", "ad": "AD-102", "page": "LP-B", "delay_min": 4, "channel": "SMS", "outcome": "closed_won", "feedback_sent": True},
    {"lead_id": "L-2012", "name": "Ryan Cole", "ad": "AD-101", "page": "LP-A", "delay_min": 77, "channel": "Phone", "outcome": "stale", "feedback_sent": False},
]

# Funnel counts from the fixture campaign-totals table. These are the whole
# campaign (60 leads), not just the 12 traced sample.
FUNNEL = {
    "clicks": 821,
    "leads": 60,
    "qualified": 15,
    "booked": 11,
    "showed": 7,
    "closed": 2,
}

# Thresholds for the speed-to-lead split (minutes).
FAST_UNDER_MIN = 10    # under this converts
SLOW_OVER_MIN = 130    # over this dies


def section(title):
    """Print a section header."""
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def campaign_totals():
    """Sum the ad rows, cross-check against the fixture, and print economics."""
    section("CAMPAIGN TOTALS (detected from ads_export + funnel counts)")

    spend = sum((ad["spend"] for ad in ADS), Decimal("0"))
    impressions = sum(ad["impressions"] for ad in ADS)
    clicks = sum(ad["clicks"] for ad in ADS)
    ad_leads = sum(ad["leads"] for ad in ADS)

    # Cost per lead and cost per booked, both from the fixture campaign totals.
    cost_per_lead = (spend / Decimal(FUNNEL["leads"])).quantize(TWO_DP, rounding=ROUND_HALF_UP)
    cost_per_booked = (spend / Decimal(FUNNEL["booked"])).quantize(TWO_DP, rounding=ROUND_HALF_UP)

    print(f"Spend            : {gbp(spend)}   (across {len(ADS)} ad angles)")
    print(f"Impressions      : {impressions:,}")
    print(f"Clicks           : {clicks}")
    print(f"Leads            : {FUNNEL['leads']}   (ad-row leads sum to {ad_leads})")
    print(f"Qualified        : {FUNNEL['qualified']}")
    print(f"Booked           : {FUNNEL['booked']}")
    print(f"Showed           : {FUNNEL['showed']}   (show rate {FUNNEL['showed']}/{FUNNEL['booked']})")
    print(f"Closed won       : {FUNNEL['closed']}")
    print(f"Cost per lead    : {gbp(cost_per_lead)}   ({gbp(spend)} / {FUNNEL['leads']})")
    print(f"Cost per booked  : {gbp(cost_per_booked)}   ({gbp(spend)} / {FUNNEL['booked']})")

    # Hard cross-checks: the printed totals must equal the fixture exactly.
    assert spend == Decimal("971"), f"spend mismatch: {spend}"
    assert impressions == 41800, f"impressions mismatch: {impressions}"
    assert clicks == 821, f"clicks mismatch: {clicks}"
    assert ad_leads == 60, f"ad-row leads mismatch: {ad_leads}"
    assert clicks == FUNNEL["clicks"], "clicks disagree with funnel counts"
    assert cost_per_lead == Decimal("16.18"), f"CPL mismatch: {cost_per_lead}"
    assert cost_per_booked == Decimal("88.27"), f"CPB mismatch: {cost_per_booked}"


def page_conversion():
    """Print per-page conversion and flag the worst qualifier as a leak."""
    section("PER-PAGE CONVERSION (detected leak: weak qualification)")

    total_visits = sum(p["visits"] for p in PAGES)
    total_subs = sum(p["subs"] for p in PAGES)
    total_qual = sum(p["qualified"] for p in PAGES)

    print(f"{'page':<6}{'visits':>8}{'subs':>7}{'qual':>6}  {'sub_rate':>9}{'qual_rate':>11}  note")
    print("-" * 68)
    worst = None
    for p in PAGES:
        sub_rate = Decimal(p["subs"]) / Decimal(p["visits"]) * 100
        # Qualified rate is measured against submissions (of the leads, how many qualify).
        qual_rate = Decimal(p["qualified"]) / Decimal(p["subs"]) * 100
        print(f"{p['page_id']:<6}{p['visits']:>8}{p['subs']:>7}{p['qualified']:>6}"
              f"  {sub_rate.quantize(TWO_DP)!s:>8}%{qual_rate.quantize(TWO_DP)!s:>10}%  {p['note']}")
        if worst is None or qual_rate < worst[1]:
            worst = (p["page_id"], qual_rate)

    print("-" * 68)
    print(f"{'TOTAL':<6}{total_visits:>8}{total_subs:>7}{total_qual:>6}")
    assert total_visits == 531, f"page visits mismatch: {total_visits}"
    assert total_subs == 45, f"page subs mismatch: {total_subs}"
    assert total_qual == 15, f"page qualified mismatch: {total_qual}"

    print()
    print(f"LEAK: {worst[0]} is the worst qualifier "
          f"({worst[1].quantize(TWO_DP)}% of its leads qualify). "
          "High curiosity, low intent. Evidence: LP-C 112 visits -> 7 subs -> 1 qualified.")


def speed_to_lead():
    """Split the traced leads on response delay and flag the slow ones."""
    section("SPEED-TO-LEAD SPLIT (detected leak: slow response)")

    fast = [ld for ld in LEADS if ld["delay_min"] < FAST_UNDER_MIN]
    slow = [ld for ld in LEADS if ld["delay_min"] > SLOW_OVER_MIN]

    print(f"Fast replies (under {FAST_UNDER_MIN} min): {len(fast)}")
    for ld in fast:
        print(f"  {ld['lead_id']} {ld['name']:<13} {ld['delay_min']:>3} min -> {ld['outcome']}")

    print(f"\nSlow replies (over {SLOW_OVER_MIN} min): {len(slow)}")
    for ld in slow:
        print(f"  {ld['lead_id']} {ld['name']:<13} {ld['delay_min']:>3} min -> {ld['outcome']}")

    print()
    fast_wins = [ld for ld in fast if ld["outcome"] == "closed_won"]
    slow_dead = [ld for ld in slow if ld["outcome"] in ("no_contact", "unqualified")]
    print(f"LEAK: fast replies convert ({len(fast_wins)} of {len(fast)} closed won), "
          f"slow replies die ({len(slow_dead)} of {len(slow)} went cold). "
          "Evidence: Nina 7 min / Helen 4 min closed; Amira 140, Karl 131, Daniel 169 died.")


def tracking_gap():
    """Flag the CAPI / event-feedback gap from the traced leads."""
    section("TRACKING / EVENT-FEEDBACK GAP (detected leak: missing feedback)")

    no_feedback = [ld for ld in LEADS if not ld["feedback_sent"]]
    with_feedback = [ld for ld in LEADS if ld["feedback_sent"]]
    print(f"Events fed back : {len(with_feedback)} of {len(LEADS)} traced leads "
          f"({', '.join(ld['name'] for ld in with_feedback)})")
    print(f"LEAK: {len(no_feedback)} of {len(LEADS)} traced leads never sent a conversion "
          "event back to the platform. Only the two closed_won leads did. The platform keeps "
          "optimising for cheap form-fills instead of booked inspections.")


def main():
    print("Paid Ads OS -- leak-map-build (detect engine)")
    print("Fixture: Apex Roofing, week of 2026-07-01. Read live, write never.")
    campaign_totals()
    page_conversion()
    speed_to_lead()
    tracking_gap()
    print()
    print("Detect pass complete. Drafting fixes is action-staging's job, not this engine's.")


if __name__ == "__main__":
    main()
