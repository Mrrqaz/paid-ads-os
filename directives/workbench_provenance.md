# Directive: workbench-provenance

**Layer:** Control (substrate). One of the four controls under the 5-stage pipeline.
**Verb:** hold state. I maintain per-row metadata. I do not detect, draft, hold-for-approval, learn, report, or answer.

## Goal

Keep the owner's workbench honest. Every lead row that any skill writes carries the same
provenance envelope: where the lead came from, how fast it was answered, which leak stage it
sits in, what action was recommended, and its gate status. Each row drills back to the actual
staged rows that prove it. If a row cannot be traced, I raise a provenance bug rather than
invent a source. I run underneath the whole flow, current on every row write.

## Inputs

- The traced lead rows (the 12-lead sample in `context/funnel-fixture.md`, and any campaign row).
- The staged sources those rows join back to: `ads_export`, `page_variants`, `lead_events`,
  `follow_up_log`.
- Metadata handed to me by other skills (I carry it, I do not author it):
  - leak stage / category from `leak-map-build` (detect).
  - recommended action from `action-staging` (draft).
  - gate status from `approval-gate` (hold).
  - proposed-rule references from `learning-loop` (learn).

## The provenance envelope (the ~six fields I carry per row)

1. **source** - the first-touch ad and the page it landed on (e.g. `AD-101 -> LP-A`).
2. **delay** - response time and channel from the follow-up log (e.g. `58 min, WhatsApp`).
3. **leak stage** - the funnel stage where this row leaked, as classified by `leak-map-build`
   (e.g. `booked-not-showed / no-show`). I record it; I do not decide it.
4. **recommended action** - the draft `action-staging` produced for this row (e.g.
   `no-show recovery drafted`). I carry the pointer; I do not write the draft.
5. **gate status** - the hold state from `approval-gate` (e.g. `held, waiting for owner`).
   I mirror it; I do not release or hold anything.
6. **drill-back** - the row id plus the exact fixture rows that back every field above (the
   `lead_events` row and the `follow_up_log` row). In a live build the `lead_events` row mirrors the
   lead's **GoHighLevel** CRM record (the system of record) and the booked/showed status mirrors
   **Cal.com** (the no-show source of truth). I carry the mirror; I am not the system of record.
   Stack map: `context/integrations.md`.

## Steps

1. On every row write, assemble the envelope for that lead id.
2. Pull source from `ads_export` + `page_variants` (first-touch ad -> page). Pull delay + channel
   from `follow_up_log`. Record the leak stage exactly as `leak-map-build` set it.
3. Attach the `action-staging` recommended-action pointer and the `approval-gate` gate status by
   reference. Never re-derive them.
4. Resolve the drill-back: confirm the row id maps to a real `lead_events` row and, where a
   follow-up exists, a real `follow_up_log` row.
5. If any drill-back link is missing or dangling, write the field as `unverified` and raise a
   **provenance bug** naming the row and the missing link. Do not guess a source to fill the gap.
6. Return the envelope. Writing the leak, the draft, the hold, or the answer is another skill's job.

## Edge cases

- **Meta instant-form lead with no landing page** (e.g. AD-104): source is `AD-104 -> instant form`,
  page field is `n/a`, not a fabricated LP.
- **No follow-up yet**: delay is `none logged`, not `0`. `0` would falsely read as instant.
- **Leak stage not yet set** (row written before `leak-map-build` ran): leak stage is `pending`,
  not a guessed category.
- **Conflicting metadata** (two skills disagree on a row's gate status): I record the value from
  the owning skill (`approval-gate`) and flag the conflict as a provenance bug; I do not adjudicate.
- **Dangling drill-back**: raise the bug, mark `unverified`, never invent.

## Boundary

- I maintain the row metadata. I do **not** detect leaks (that is `leak-map-build`), draft
  actions (`action-staging`), hold edge actions for approval (`approval-gate`), learn rules
  (`learning-loop`), assemble the report (`next-test-report`), or answer questions (`funnel-query`).
- I carry the leak stage, recommended action, and gate status other skills set. I never set them.
- I never invent a source. A missing trace is a bug I report, not a value I fabricate.

## Related

- `CLAUDE.md` - the who-owns-what ownership map (the authority).
- `context/funnel-fixture.md` - the fixture and the six leak incidents.
- `.claude/skills/workbench-provenance/SKILL.md` - the skill built from this directive.

## Changelog

- 2026-07-05 - Initial directive. Provenance envelope (source, delay, leak stage, recommended
  action, gate status, drill-back), Maya Green (L-2001) worked example, boundary against
  detect/draft/hold/learn/report/answer, provenance-bug rule for missing drill-backs.
- 2026-07-09 - Named the live systems the rows mirror: `lead_events` mirrors the GoHighLevel CRM
  record (system of record), booked/showed mirrors Cal.com (no-show source of truth). Provenance
  carries the mirror; it is not the system of record. Intended integrations only; nothing wired.
