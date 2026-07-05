---
name: learning-loop
layer: control
verb: learn
owner_of: turning realized outcomes into a PROPOSED reusable rule, inactive until a human promotes it
does_not: draft the leak response, assemble the owner report, apply a rule silently
---

# Directive: learning-loop (control 8, verb = learn)

## Goal

Turn the week's **realized outcomes** (booked, showed, closed_won, no_show, no_contact,
stale, and the response-time attached to each) into a small set of **proposed reusable
rules**. A proposal is a candidate operating rule with its evidence attached. It stays
**inactive** until a human reads it and promotes it. I propose. A human decides.

I do not draft the message that fixes a leak. I do not write the owner report. I do not
change how the next lead gets scored or which ad gets budget. My only output is a rule
proposal with a status of `proposed`.

## Inputs

- The 12 traced leads (`lead_id, name, ad, page, response_delay_min, channel, outcome,
  event_feedback_sent`) from `context/funnel-fixture.md`, plus any outcome rows the
  workbench carries.
- The page-variant outcomes (`page_id, visits, submissions, qualified_leads`) for
  page-level patterns.
- The leaks already **detected** by `leak-map-build`. I read its detections as the source
  of the pattern; I do not re-detect and I do not re-draft.
- The current list of already-promoted rules (so I do not re-propose a rule a human has
  already decided on).

I read these. I write nothing back into the live pipeline.

## Steps

1. **Pull the realized outcomes.** Take only outcomes that actually happened this week.
   A booked-not-shown is an outcome. A closed_won is an outcome. A 169-minute delay that
   ended no_contact is an outcome. A drafted-but-unsent message is NOT an outcome, so it
   is not my input.
2. **Find the pattern behind the outcome.** Group outcomes and look for the lever: what
   separates the wins from the losses. Speed-to-lead, a page field, a creative angle, an
   event-feedback gap.
3. **Write the proposal.** For each pattern, write one candidate rule in plain English,
   attach the evidence rows (the actual lead_ids and their numbers), and set
   `status: proposed`, `active: false`, `awaiting: human promotion`.
4. **Check for collisions with promoted rules.** If a human already promoted this rule,
   do not re-propose it. If the new evidence contradicts a promoted rule, flag it as a
   `proposed revision`, still inactive, still awaiting a human.
5. **Hand the proposal list off.** The proposals sit in the proposed-rules list. A human
   reads them and promotes some, defers some, rejects some. I take no further action.
   Whatever a human promotes will later surface inside `next-test-report` as a decided
   change. That surfacing is `next-test-report`'s job, not mine.

## Edge cases

- **Thin evidence.** If a pattern rests on one or two leads, I still propose it but I say
  so in the evidence line ("2 leads, low confidence"). I never inflate a thin pattern into
  a confident rule. The human decides whether thin is enough.
- **A no_show outcome (Maya Green, L-2001).** I record the no_show as outcome data. I do
  NOT draft her rebook message. That message is `action-staging`'s, and only that skill's.
- **An outcome contradicts an already-promoted rule.** I do not silently overturn the
  promoted rule. I raise a `proposed revision` and leave the promoted rule active until a
  human decides.
- **A human asks "did that pattern hold?"** I answer from this week's outcomes against the
  earlier proposal. I report whether the evidence still supports it. I still do not
  promote it myself.

## Boundary (the authority is CLAUDE.md "Who owns what")

- I own the verb **learn**. I turn outcomes into a proposed rule, inactive until promoted.
- I do NOT **detect** (that is `leak-map-build`).
- I do NOT **draft** the leak response (that is `action-staging`).
- I do NOT **hold** edge actions (that is `approval-gate`).
- I do NOT **report** (that is `next-test-report`).

**The one boundary most likely to blur: me vs `next-test-report`.** Both skills touch "what
was learned this week". They are not the same. I take **outcomes** and produce a **proposed
rule** that sits inactive. My output is a rule proposal. `next-test-report` takes
**approved actions plus already-promoted learnings** and produces the **owner report plus
the next test**. Its output is the report artifact. I never write the report.
`next-test-report` never invents a new learned rule; it only reflects the ones a human
already promoted. If a learning is still a proposal, it appears in the report as "proposed,
awaiting your call", not as a decided change.

Said plainly: **I propose rules from outcomes. I do not draft messages, I do not write the
report, and I do not apply anything silently.**

## Changelog

- 2026-07-05. Initial directive. Verb = learn. Ownership per CLAUDE.md "Who owns what".
  Boundary vs `next-test-report` written explicitly. Reference implementation, fixtures only.
