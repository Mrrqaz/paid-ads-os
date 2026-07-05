---
name: cost-and-risk-control
description: Decide whether a piece of work needs the model or a deterministic script can settle it, and hold the no-paid-API line so the demo runs on fixtures. Use when asking "does this need the model", "keep the cost down", "route this work", "deterministic or AI", or "is this safe to run on fixtures". Routes work between a deterministic engine and a model call and enforces the cost/risk boundary; it does not categorise or join itself.
user_invocable: true
---

# Cost + Risk Control

## What this is and why it exists

I stand in front of every step in the paid-ads close that could call the model and pick the engine: a deterministic path, or a model call. Most of this close is deterministic and should never touch the model. Summing spend across the ad rows, joining a follow-up delay to a lead outcome, counting page conversions, these are formulas and joins on known keys. Spending a model read on them is waste, and it is less auditable: a formula shows its working, a generation asks you to trust it. So I route deterministic work to code and reserve the model for what genuinely needs judgment.

The second half of my job is the risk boundary. This whole demo runs on staged fixtures. No step calls a live or paid ad API, spends budget, edits a live ad, or fires a pixel/CAPI event. Anything that would is an edge action, and it does not run here, it routes to `approval-gate`. I hold that line even when a live call would be cheaper or faster.

I decide which engine runs the work and whether it is safe to run at all. I do not run it. `leak-map-build`, `action-staging`, and the execution scripts do their own jobs on whichever engine I hand them.

## Operating rules

- **Deterministic first, always.** Before any model call I check for a path that fully settles the input: a structured import, a formula/aggregation, a fixture join on a known key, a promoted rule, or a cache hit.
- **Model only where structure runs out.** Work that needs interpretation, tone, or judgment over the deterministic counts routes to the model. Nothing else does.
- **A determinable input is never sent to the model.** If code can settle it, code settles it.
- **No paid or live API, ever, in this demo.** Every input is a staged fixture. A step that would spend, send, edit a live ad, or write a pixel/CAPI event is an edge action and routes to `approval-gate`, not to an engine here.
- **When unsure, treat it as model work.** A wrong deterministic shortcut looks settled when it is not, which is worse than a justified model call.
- **I route, I never perform.** I do not categorise, join, detect, draft, score, or approve. I choose the engine, enforce the boundary, and hand off.

## Steps

1. Take the piece of work about to run.
2. Run the deterministic checks in order: structured import, formula/aggregation, fixture join on a known key, promoted-rule lookup, cache hit.
3. If any check fully settles the input, route it to that deterministic path and record which formula or join settled it. No model call.
4. If every check misses, route it to the model, and only then.
5. Before either engine runs, confirm the input is a staged fixture and the step calls no live or paid ad API. If it would spend, send, edit an ad, or fire an event, route it to `approval-gate` instead.
6. Hand the routed work to the skill or script that owns it. Stop there.

## Worked Example (fictional)

Apex Roofing, week of 2026-07-01. Several steps, one router.

**The campaign sums, deterministic, no model call.** Spend across the 8 ad rows is GBP 971. Impressions 41,800, clicks 821, leads 60. Each is a column aggregation over `ads_export`. A formula settles all of them with zero model tokens, and the formula is its own audit trail. I never send these to the model, because there is nothing to judge.

**The follow-up join, deterministic, no model call.** Joining each lead's `follow_up_log` response delay to its `lead_events` outcome is a join on lead_id: Maya 58 min then no_show, Nina 7 min then closed_won, Amira 140 min then unqualified. Code settles it. The speed-to-lead pattern falls out of the join, not out of a generation.

**Maya Green's recovery message, model, earns its cost.** Drafting a warm no-show rebook message to L-2001 needs tone and judgment. No formula produces it. So I route it to the model, and that is the whole of my decision. Writing the message itself belongs to `action-staging`, not me.

**Is LP-C a real leak, model judgment.** LP-C pulls 112 visits, 7 submissions, 1 qualified. The counts are deterministic; deciding whether 1-of-7 is a real intent leak or small-sample noise is judgment on top of them, so that call routes to the model.

**The boundary, held throughout.** Sending Maya's message, editing the LP-C pairing, or writing the missing qualified/booked events back to Meta are all edge actions. None of them runs here. Each routes to `approval-gate`, and none touches a live ad API. Same close: rows settled by code, judgment reserved for the model, and every risky action held off the wire.

## Adapted from

Anthropic's *Equipping agents for the real world with Agent Skills* engineering guidance (VERIFIED this session by fetch): it is explicit that deterministic operations belong in code, not the inference loop, because "certain operations are better suited for traditional code execution" and code gives "the deterministic reliability that only code can provide," at lower token cost than generation. That is this skill's thesis applied to a paid-ads close. The routing mechanic also mirrors the **Claude Code Router** (github.com/musistudio/claude-code-router, VERIFIED by fetch as a real local gateway that routes each request to a backend by rule, with fallback and model-prefix routing). Its exact named route categories I did not re-confirm, so treat that detail as LIKELY. I hedge popularity: I make no claim about its star count or adoption, only that it is a real, working project. My sibling `ai-bookkeeper-os` `cost-and-model-routing` skill runs the same deterministic-check-first discipline; I re-verified both external sources directly this session rather than leaning on that reuse.

## Rules

- Deterministic first. The model is the fallback, not the default.
- No paid or live ad API in this demo. Every input is a staged fixture. Edge actions route to `approval-gate`.
- A formula is more auditable than a generation. Prefer the auditable engine whenever both would work.
- When it is unclear whether a path is truly deterministic, route to the model rather than guess.
- I route between engines and enforce the cost/risk boundary. I do not categorise or join myself. Detection is `leak-map-build`'s; drafting is `action-staging`'s.
