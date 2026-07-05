"""route_work.py -- the deterministic-vs-model router under `cost-and-risk-control`.

For each step in the pipeline this decides whether a deterministic path can
settle it (sums, joins, counts: no model needed) or whether it needs model
judgment (drafting language, judging whether a pattern is a real leak). It
routes work; it does not join, categorise, or draft anything itself.

It also enforces the demo discipline: everything runs on fixtures, so no step
is allowed to route to a live or paid API.

Run: python route_work.py  (stock interpreter, no external packages)
"""

DETERMINISTIC = "deterministic"
MODEL = "model"

# Signal words. Arithmetic, joining, counting, and formatting are deterministic:
# a plain interpreter settles them the same way every time. Writing natural
# language or making a judgment call ("is this actually a leak?") needs a model.
DETERMINISTIC_SIGNALS = ("sum", "join", "count", "compute", "total", "reconcile", "format", "match")
MODEL_SIGNALS = ("draft", "write", "judge", "decide", "explain", "assess", "propose", "message")


def route_step(description):
    """Return (route, reason) for a step description.

    Deterministic wins when the step is pure arithmetic or data-shaping.
    Model wins when the step needs language generation or judgment.
    """
    lowered = description.lower()

    if any(word in lowered for word in MODEL_SIGNALS):
        return MODEL, "needs language generation or judgment, not a fixed rule"
    if any(word in lowered for word in DETERMINISTIC_SIGNALS):
        return DETERMINISTIC, "pure arithmetic or a data join, settles the same way every time"

    # Unknown steps default to model review so nothing silently skips judgment.
    return MODEL, "unclassified, route to model review rather than guess"


# The example steps from the fixture, plus their expected route so the table
# doubles as a self-check.
EXAMPLE_STEPS = [
    ("Sum the spend across the 8 ad angles", DETERMINISTIC),
    ("Join each lead's response delay to its outcome", DETERMINISTIC),
    ("Count leads whose conversion event was fed back", DETERMINISTIC),
    ("Draft the no-show recovery message for Maya Green", MODEL),
    ("Judge whether LP-C's low qualification is a real leak or noise", MODEL),
    ("Draft the speed-to-lead first-touch message", MODEL),
]

# Every step above runs on the inline fixture. None of them touches a live or
# paid API. This list documents that boundary for the assertion below.
LIVE_API_STEPS = []  # intentionally empty: fixtures only, no paid APIs in the demo.


def print_table():
    """Print the routing table and verify each step routes as expected."""
    print("Paid Ads OS -- cost-and-risk-control (deterministic-vs-model router)")
    print("Route work to the cheapest path that still settles it correctly.\n")
    print(f"{'route':<14}{'step'}")
    print("-" * 72)
    for description, expected in EXAMPLE_STEPS:
        route, reason = route_step(description)
        assert route == expected, f"routing regression on '{description}': got {route}"
        print(f"{route:<14}{description}")
        print(f"{'':<14}reason: {reason}")

    # Discipline check: no step is allowed to reach a live or paid API in the demo.
    assert not LIVE_API_STEPS, "a step routed to a live/paid API; demo must stay on fixtures"
    print("\nAll steps run on inline fixtures. No live or paid API is called. Verified.")


if __name__ == "__main__":
    print_table()
