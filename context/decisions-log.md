# Decisions log (fictional)

The standing rules this system runs under. Written as dated decisions so the reasoning is
visible, not buried in code. Fictional demo content, but these are the real design principles
the system is built on. When a skill has to choose, it chooses the way these decisions say.

---

## 2026-06-30: The system reads live accounts, it never writes them

Everything the system does runs on **staged exports** (ad export, page variants, lead events,
follow-up log). It reads. It never touches a live ad account, never changes a budget, never
edits a live ad, never fires a pixel or CAPI event, never sends to a lead on its own. Every one
of those is an **edge action** and goes through `approval-gate`.

Why: a paid-ads system that can move spend or send on its own is one bad row away from wasting
real money in front of a real audience. The whole trust model is that the system prepares and
the owner releases.

## 2026-07-01: One skill detects, one drafts, one holds, one learns

For any leak, the skill that **finds** it is not the skill that **drafts** the fix, is not the
skill that **holds** the send, is not the skill that **proposes** the rule. `leak-map-build`
detects. `action-staging` drafts. `approval-gate` holds. `learning-loop` proposes. This is a
hard boundary, written into the ownership map in `CLAUDE.md`, so two skills can never both claim
the same incident and quietly disagree about who owns it.

Why: an earlier sibling repo shipped a real bug where two skills both claimed the same incident
because the boundary lived only in their heads. Here the boundary is written down first.

## 2026-07-02: Nothing goes to a lead or a platform without the owner's yes

External sends (speed-to-lead messages, no-show recovery), ad edits, budget changes, and
pixel/CAPI writes all wait for the owner. The system drafts the message and stages the action;
the owner reads it and releases it. There is no "trusted enough to send on its own" tier.

Why: the leads are real people and the ad account spends real money. The owner is the single
approver (`context/business-profile.md`), and the gate is unconditional.

## 2026-07-03: The report is prepared, never "already done"

`next-test-report` presents a **prepared** owner report and a next test to run. It never says an
action has been taken unless the owner approved it. A drafted no-show recovery message is
"drafted, waiting", not "sent". A proposed budget shift is "proposed", not "applied".

Why: the fastest way to lose an owner's trust is to imply the system did something it only
staged. Prepared-not-done is the honest default.

## 2026-07-04: A learned rule is a proposal until a human promotes it

When outcomes teach something ("speed-to-lead under 10 min is the biggest lever", "the drone
angle underqualifies"), `learning-loop` writes it as a **proposed** rule that sits inactive. It
does not silently change how the next lead gets scored or which ad gets the budget. A human
reads the proposal and promotes it, or does not.

Why: a system that rewrites its own targeting from a week of noisy data will chase ghosts. The
learning is real; the promotion is human.

## 2026-07-05: funnel-query answers from the staged rows, it never recomputes

The read-side skill answers questions strictly from the reconciled fixture and cites the row
behind each figure. It does not re-run the joins, re-score a lead, or invent a number that
isn't already in the data. If the answer isn't in the rows, it says so.

Why: the read side has to be trustworthy precisely because it's the surface the owner asks
questions of. An answer that quietly recomputes could disagree with the report next to it. One
number, one source.

## Related

- `CLAUDE.md`: the ownership map these decisions enforce
- `context/funnel-fixture.md`: the worked instance of the detect/draft/hold/learn boundary
