# Directive: cost-and-risk-control

## Goal

Decide, for each piece of work in the paid-ads close, whether a deterministic script settles it or the model is genuinely needed, and hold the no-paid-API line so the whole demo runs on staged fixtures. Spend tokens only where judgment earns them, and never let a step touch a live or paid ad API.

I route work between the deterministic engine and the model. I do not categorise, join, draft, or detect myself. Those verbs belong to `leak-map-build`, `action-staging`, and the execution scripts. I choose the engine and hand off.

## Inputs

- The step about to run (a sum, a join, a draft, a judgment call), before it picks an engine.
- The four staged fixtures only: `ads_export`, `page_variants`, `lead_events`, `follow_up_log` (see `context/funnel-fixture.md`). No live account, no live ad API.
- The deterministic paths available: a structured import, a formula/aggregation, a fixture join on a known key (ad_id, page_id, lead_id), a promoted rule, a cache hit.

## Steps

1. Take the piece of work about to run.
2. Run the deterministic checks in order: is it a structured import, a formula/aggregation, a fixture join on a known key, a promoted-rule lookup, or a cache hit?
3. If any check fully settles the input, route it to that deterministic path (an `executions/` script). Record which formula or join settled it as the audit trail. No model call.
4. If every check misses (the work needs interpretation, tone, or a judgment call over the deterministic counts), route it to the model, and only then.
5. Before either engine runs, confirm the input is a staged fixture and the step calls no live or paid ad API. If a step would spend, edit a live ad, or fire a pixel/CAPI event, it is an edge action: it does not run here, it routes to `approval-gate`.
6. Hand the routed work to the skill or script that owns it. Stop there. What that owner produces is not mine.

## Routing calls on this fixture (LIKELY route-categories, stated honestly)

- Summing spend across the 8 ad rows (GBP 971), impressions (41,800), clicks (821), leads (60): deterministic aggregation, no model.
- Joining `follow_up_log` response delay to `lead_events` outcome (the speed-to-lead pattern): deterministic join on lead_id, no model.
- Page-level conversion counts (LP-A 268 to 27 to 8, LP-B, LP-C): deterministic, no model.
- Drafting the warm no-show recovery message to Maya Green (L-2001): model work. Tone and judgment, owned by `action-staging`, not me.
- Deciding whether LP-C's 1-of-7 qualified is a real leak or small-sample noise: model judgment on top of the deterministic counts.

## Edge cases

- **Unsure whether a path is truly deterministic.** Treat it as model work. A wrong deterministic shortcut looks settled when it is not, which is worse than a justified model call.
- **A step wants to spend, send, edit a live ad, or write a pixel/CAPI event.** It never runs here. It routes to `approval-gate`. I hold the no-paid-API line even when the model would be cheaper.
- **A determinable input arrives dressed as a judgment call.** If code can settle it, code settles it. I do not pay the model to sum a column.
- **A model output is cheap to re-derive deterministically.** Prefer the deterministic engine when both would work, because a formula is more auditable than a generation.

## Boundary

I own the deterministic-vs-model routing decision and the no-paid-API discipline. I route work; I do not categorise, join, detect, or draft. I never call a live ad API. Every input is a staged fixture. Detection is `leak-map-build`'s; drafting is `action-staging`'s; holding edge actions is `approval-gate`'s; proposing rules is `learning-loop`'s.

## Changelog

- 2026-07-05: Initial directive. Routing policy stated, deterministic-first, no-paid-API line held on fixtures. Not wired to a live router.
