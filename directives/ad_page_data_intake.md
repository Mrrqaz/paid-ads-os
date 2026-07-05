# Directive: ad-page-data-intake (pipeline stage 2)

## Goal

Turn the four staged funnel exports into one clean, normalised, de-duplicated set of rows that
every downstream stage can trust, without ever touching a live ad account. I bring data in and I
make it consistent. I do not diagnose leaks, categorise outcomes, or draft anything.

I am stage 2 of the pipeline. `starting-state-check` (stage 1) hands me the input list and the
branch (Apex is "existing pipeline leaking after the click"). I hand `leak-map-build` (stage 3) a
tidy, id-stable dataset it can join on.

## Inputs (four staged sources)

All are sanitized fixture exports. None is pulled from a live account in this repo.

1. **ads_export** - ad-level performance. Columns: `ad_id, angle, campaign, spend_gbp,
   impressions, clicks, leads, frequency, status, first_touch_source`.
2. **page_variants** - landing-page performance. Columns: `page_id, headline, cta, form_fields,
   visits, submissions, qualified_leads, note`.
3. **lead_events** - the traced leads with their outcome and timestamps. Columns: `lead_id,
   lead_name, source_ad, page_id, response_delay_min, channel, outcome, event_feedback_sent`.
4. **follow_up_log** - the response-timing record. Carries `delay_minutes` per lead (the raw field
   behind `response_delay_min` on lead_events).

## Steps

1. **Load each source as-is.** Read the four staged exports into working sets. Read only; write
   nothing back to any source system.
2. **Normalise columns to the canonical schema.** Map each source's headers to fixed field names
   and types: money as `spend_gbp` (GBP, 2dp), counts as integers (`impressions`, `clicks`,
   `leads`, `visits`, `submissions`, `qualified_leads`), timing as `response_delay_min` /
   `delay_minutes` (integer minutes), booleans normalised (`event_feedback_sent` -> yes/no).
   Trim, case-fold enum values (`status`, `channel`, `outcome`) without inventing new categories.
3. **Assign stable ids.** Preserve the source ids where present (`ad_id`, `page_id`, `lead_id`).
   Assign a stable intake row id where a source lacks one. Same input in, same ids out (idempotent).
4. **Flag rows missing required fields.** A row missing a required field is flagged
   `needs_field: <field>` and passed through, not dropped and not guessed. Required per source:
   ads_export needs `ad_id` + `spend_gbp`; page_variants needs `page_id` + `visits` + `submissions`;
   lead_events needs `lead_id` + `outcome`; follow_up_log needs `lead_id` + `delay_minutes`.
5. **De-duplicate at the row level.** Drop an exact repeat row (same source, same id, same values)
   and record that a repeat was dropped. Do not merge two distinct rows and do not collapse rows
   that merely share a value (two leads on the same ad are two rows).
6. **Emit numeric observations, not diagnoses.** Where a normalised figure is worth passing
   downstream (for example a low submission-to-visit ratio on a page), attach it as a plain data
   observation on the row. I state the number; I never say why or what to do. `leak-map-build`
   owns detection.
7. **Hand off.** Emit the normalised, id-stable, de-duplicated dataset plus the flag/observation
   list to `leak-map-build`.

## Edge cases

- **Missing required field** -> flag `needs_field`, keep the row, never fabricate a value.
- **Unknown enum value** (a `status` or `outcome` not in the known set) -> keep it verbatim, flag
  `unknown_enum`, do not remap it to the nearest known value.
- **Cross-source key mismatch** (a `lead_id` in follow_up_log with no matching lead_events row, or
  a `source_ad` not in ads_export) -> flag `orphan_key`; do not invent the missing parent row. The
  join is stage 3's to reason about.
- **Totals that do not reconcile** (source column sums disagreeing with the campaign-total sheet)
  -> flag `sum_mismatch` with both figures; do not silently correct either side.
- **Exact repeat row** -> drop one copy, record the drop count. **Near-duplicate** (same id,
  differing values) -> keep both, flag `conflict`, escalate downstream. Merging is not my call.
- **A live-account pull is requested** -> refuse. This stage runs on staged fixtures only.

## Boundary

- I own **importing and normalising** the four sources. That is the whole job.
- I do **not** detect or diagnose leaks. Finding page mismatch, weak qualification, slow
  speed-to-lead, no-shows, tracking gaps, and wasted spend is `leak-map-build` (stage 3), the sole
  `detect` owner.
- I do **not** categorise outcomes into leak types, draft speed-to-lead / no-show / page / tracking
  responses (`action-staging`, stage 4), hold sends (`approval-gate`), propose rules
  (`learning-loop`), or write the report (`next-test-report`).
- I never touch a live ad account, never spend, never edit an ad, never fire a pixel/CAPI event,
  never message a lead. Everything I read is a staged export.

Per the `CLAUDE.md` ownership map: one verb per skill per incident. My verb is **import/normalise**.
When I surface that LP-C shows 7 submissions from 112 visits, that is an observation I pass forward,
not a detected leak. `leak-map-build` detects it.

## Changelog

- 2026-07-05 - Initial directive. Stage-2 intake SOP: four sources, normalise -> stable ids ->
  flag missing/unknown/orphan/mismatch -> row-level dedup -> hand off. Boundary fixed to
  import/normalise only; detection, drafting, and outcome categorisation explicitly disowned.
