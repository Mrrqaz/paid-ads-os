"""write_owner_report.py -- the report writer under `next-test-report`.

This assembles the APPROVED actions and the PROMOTED learnings into the
owner-facing report plus the single next test. It reflects decisions a human
already made. It does not detect leaks (that is leak-map-build), does not
invent a new learned rule (that is learning-loop, and only as a proposal),
and never claims an unapproved action was taken.

Every line is labelled honestly: prepared, approved, proposed, or sent-because-
approved. A proposed learning appears as "awaiting your call", not as a done
change.

Run: python write_owner_report.py  (stock interpreter, no external packages)
"""

from decimal import Decimal, ROUND_HALF_UP

TWO_DP = Decimal("0.01")

# Funnel summary carried over from the detected fixture totals. This engine
# reports these numbers, it does not recompute the pipeline.
FUNNEL_SUMMARY = {
    "spend": Decimal("971"),
    "clicks": 821,
    "leads": 60,
    "qualified": 15,
    "booked": 11,
    "showed": 7,
    "closed": 2,
    "cost_per_lead": Decimal("16.18"),
    "cost_per_booked": Decimal("88.27"),
}

# Approved actions: the owner released these through the approval gate. Status
# tells the exact truth about what happened.
APPROVED_ACTIONS = [
    {
        "action": "Maya Green no-show recovery message (rebook the inspection)",
        "status": "approved + sent",
        "note": "Owner released it through the gate, so it went out.",
    },
    {
        "action": "LP-A: add the insurer field, mirroring LP-B",
        "status": "approved",
        "note": "Approved to build. The page change is queued, not yet live.",
    },
]

# Learnings. A promoted learning is a decided change. A proposed learning is
# still awaiting the owner and must not be reported as done.
PROMOTED_LEARNINGS = [
    {
        "rule": "First response under 10 min is the single biggest lever",
        "status": "promoted",
        "evidence": "Nina 7 min and Helen 4 min closed; Amira 140, Karl 131, Daniel 169 died.",
    },
]

PROPOSED_LEARNINGS = [
    {
        "rule": "The drone-curiosity angle (AD-103 -> LP-C) underqualifies, deprioritise it",
        "status": "proposed, awaiting your call",
        "evidence": "LP-C 112 visits -> 7 subs -> 1 qualified.",
    },
]

# The single next test to run. One test, chosen deliberately.
NEXT_TEST = {
    "test": "Mirror LP-B's insurer field onto LP-A and re-measure qualified rate",
    "why": "LP-A carries the most volume but qualifies weakest (8 of 27). LP-B's extra field "
           "gets the best qualified rate. Copy the winner to the highest-volume page.",
    "success": "LP-A qualified rate rises from 8/27 toward LP-B's 6/11 over the next week.",
}


def gbp(value):
    return "GBP " + str(value.quantize(TWO_DP, rounding=ROUND_HALF_UP))


def header(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def print_report():
    print("Paid Ads OS -- next-test-report (owner report writer)")
    print("Apex Roofing, week of 2026-07-01. Prepared report, nothing filed on autopilot.")

    header("FUNNEL SUMMARY")
    f = FUNNEL_SUMMARY
    print(f"Spend {gbp(f['spend'])}  |  {f['clicks']} clicks  |  {f['leads']} leads  |  "
          f"{f['qualified']} qualified  |  {f['booked']} booked  |  "
          f"{f['showed']} showed  |  {f['closed']} closed won")
    print(f"Cost per lead {gbp(f['cost_per_lead'])}  |  cost per booked {gbp(f['cost_per_booked'])}")

    header("APPROVED ACTIONS (released by the owner through the gate)")
    for a in APPROVED_ACTIONS:
        print(f"[{a['status']}] {a['action']}")
        print(f"    {a['note']}")

    header("LEARNINGS")
    for lrn in PROMOTED_LEARNINGS:
        print(f"[{lrn['status']}] {lrn['rule']}")
        print(f"    evidence: {lrn['evidence']}")
    for lrn in PROPOSED_LEARNINGS:
        print(f"[{lrn['status']}] {lrn['rule']}")
        print(f"    evidence: {lrn['evidence']}")

    header("THE SINGLE NEXT TEST")
    print(f"Test    : {NEXT_TEST['test']}")
    print(f"Why     : {NEXT_TEST['why']}")
    print(f"Success : {NEXT_TEST['success']}")

    header("HONESTY CHECK")
    # Only the explicitly "sent" action is sent. Everything else is prepared,
    # approved-to-build, or proposed. Nothing here claims an unapproved action.
    sent = [a for a in APPROVED_ACTIONS if "sent" in a["status"]]
    print(f"Actions sent      : {len(sent)} (only the owner-released no-show recovery).")
    print(f"Actions approved  : {len(APPROVED_ACTIONS)} total, {len(APPROVED_ACTIONS) - len(sent)} approved-to-build (queued, not live).")
    print(f"Learnings promoted: {len(PROMOTED_LEARNINGS)}. Learnings still proposed: {len(PROPOSED_LEARNINGS)}.")
    print("No unapproved action is reported as taken.")


if __name__ == "__main__":
    print_report()
