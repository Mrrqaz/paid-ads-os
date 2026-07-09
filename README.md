# Paid Ads OS

A reference implementation of an agentic **paid-ads lead-gen system**: the kind of system that
takes a week of ad, page, lead, follow-up, and outcome data and turns it into a set of approved
fixes, without ever touching a live ad account on its own. It reads staged data, finds where
spend leaks between the click and the booked job, drafts the fixes, and stages them for the
owner to release.

> **Reference/example implementation.** This is a sanitized, fictional companion to a portfolio
> demo, not the live production source. All data is invented (a fictional roofing company,
> Apex Roofing Ltd). The scripts run on embedded fixtures; nothing here connects to a live ad
> account, spends money, sends a message, or fires a tracking event.

## The system, at a glance

The buyer sees a clearer paid pipeline. Underneath are staged data, gates, logs, approvals, and
no live writes. Five pipeline stages across the top, four controls underneath, plus a read-side
skill for the owner's questions.

```mermaid
flowchart TB
    subgraph pipeline["Pipeline (spend to booked)"]
        direction LR
        S1["1. starting-state-check<br/>branch the buyer,<br/>build the input list"]
        S2["2. ad-page-data-intake<br/>import + normalise<br/>the staged sources"]
        S3["3. leak-map-build<br/>join the funnel,<br/>surface every leak"]
        S4["4. action-staging<br/>draft the fixes,<br/>build the queue"]
        S5["5. next-test-report<br/>owner report +<br/>next test"]
        S1 --> S2 --> S3 --> S4 --> S5
    end

    subgraph controls["Controls underneath the flow"]
        direction LR
        C1["approval-gate<br/>hold every edge action"]
        C2["workbench-provenance<br/>every row keeps its source"]
        C3["learning-loop<br/>outcomes to proposed rules"]
        C4["cost-and-risk-control<br/>deterministic vs model,<br/>no paid APIs"]
    end

    Q["funnel-query<br/>answer the owner<br/>from the staged rows"]

    M["market-research-intake<br/>study competitor ads<br/>(Apify + Meta Ad Library)"]

    STOP["No pipeline, missing access, unsafe send,<br/>spend change, live ad edit, or tracking<br/>write stops here"]

    S1 -.->|no pipeline yet| STOP
    S4 -.->|every send, edit, spend, pixel write| C1
    M -.->|ad-angle research| S4
    pipeline --- controls
    Q -.->|reads| S5
```

## The 11 skills

| Skill | Stage / control | What it owns (one verb) |
|---|---|---|
| `starting-state-check` | stage 1 | Branch the buyer: existing pipeline leaking, or no pipeline yet. Build the input list. |
| `ad-page-data-intake` | stage 2 | Import and normalise the four staged sources. Touch no live account. |
| `leak-map-build` | stage 3 | **Detect.** Join the funnel and surface every leak with its evidence. |
| `action-staging` | stage 4 | **Draft.** Write the speed-to-lead (Twilio) message, no-show recovery, page test (Vercel), tracking task (Meta CAPI), creative refresh (Creatify). |
| `next-test-report` | stage 5 | **Report.** Assemble approved actions + promoted learnings into the owner report. |
| `approval-gate` | control | **Hold.** Every send, ad edit, budget change, page deploy, and pixel/CAPI write waits for the owner. |
| `workbench-provenance` | control | Keep every lead row carrying its source, delay, leak stage, action, and gate status; mirror the GoHighLevel / Cal.com records. |
| `learning-loop` | control | **Propose.** Turn realized outcomes into a rule that stays inactive until a human promotes it. |
| `cost-and-risk-control` | control | Route deterministic-vs-model per step. Hold the no-paid-API line. |
| `funnel-query` | read-side | Answer the owner strictly from the staged rows, citing each row. Never edits, never re-runs. |
| `market-research-intake` | market-side | **Research the market.** Study competitor ads (Apify scrape of the Meta Ad Library) and emit ad-angle research for `action-staging`. Touch no live account. |

The one rule that holds the whole thing together: **one verb per skill per incident.** The skill
that *detects* a leak is not the one that *drafts* the fix, is not the one that *holds* the send,
is not the one that *proposes* the rule. That boundary is written into `CLAUDE.md` as an
ownership map before any skill runs, so two skills can never quietly claim the same work.

## Why this shape, and where it came from

The pipeline shape (5 stages, 4 controls, a stop branch for "no pipeline yet") is taken directly
from the system's own design diagram. Each skill was then built by adapting a real, existing
Claude Code or agent pattern to this domain, rather than invented from nothing. Each skill's
`SKILL.md` has an "Adapted from" section naming its source and labelling how closely it maps:
**VERIFIED** (I confirmed the source exists and does what I say), **LIKELY** (real project, exact
mechanic inferred), or **NOT-FOUND / own design** (no close external match, so the discipline is
mine and I say so).

The sources, in brief:

- `starting-state-check` ← musistudio/claude-code-router (conditional, state-based request routing)
- `ad-page-data-intake` ← lyndonkl/claude (multi-source intake, classify + dedupe into one manifest)
- `leak-map-build` ← Anthropic's own `financial-services` GL Reconciler (join two sources, surface breaks)
- `action-staging` ← FlorianBruniaux's Claude Code issue-triage (turn detected problems into a typed, actioned queue)
- `next-test-report` ← Anthropic's `financial-services` Month-End Closer (assemble reconciled data into a signed-off pack)
- `approval-gate` ← HumanLayer + the Claude Code `PreToolUse` hook + LangChain human-in-the-loop middleware
- `workbench-provenance` ← ArunJRK/audit-flow (every step keeps a source reference and drills back)
- `learning-loop` ← BayramAnnakov/claude-reflect (learn from history, a human promotes before it takes effect)
- `cost-and-risk-control` ← Anthropic's Agent Skills engineering guidance (keep deterministic work in code) + claude-code-router
- `funnel-query` ← FareedKhan-dev/agentic-rag (answer from a store, cite the source); the read-only never-recompute discipline is my own design
- `market-research-intake` ← own design for the research-only boundary, over an Apify Meta Ad Library scraper (competitor-ad intelligence: compare what the market runs against what you run)

A build-time note on the star counts some skills mention: they were the figures I saw when I
checked during the build, they drift, and none of the design rests on them. They are there to
show a source is real and used, not to make a popularity claim.

## The 3-layer pattern

The repo mirrors the operating architecture it came from:

- **Directives** (`directives/`) hold the SOP for each skill: goal, inputs, steps, edge cases,
  the boundary. Durable operating logic.
- **Skills** (`.claude/skills/`) plus a human are the orchestration layer: they read the
  directives, run in order, make the judgment calls, hold the gates.
- **Executions** (`executions/`) are deterministic Python. Summing spend or joining two CSVs on
  a lead id needs no model, so it lives in code, not a prompt.

## Tool leverage

| Piece | Runs as | Why there |
|---|---|---|
| The funnel join, the router, the report writer | Deterministic Python (`executions/`) | Repeatable, exact, cheap. No model needed to add up 8 numbers. |
| Leak judgment, message drafting, "is this a real leak or noise" | The model, via the skills | Needs reading, tone, and judgment. |
| Every send, ad edit, spend change, pixel/CAPI write | Held behind `approval-gate` | Real money, real people, real ad account. The owner releases it. |
| The owner's questions about the week | `funnel-query`, read-only over the staged rows | Answers must match the report next to them. One number, one source. |

## Repo structure

```
CLAUDE.md                     the system shape + the ownership map (read this first)
context/
  business-profile.md         who Apex Roofing is, the funnel stages, the fixed cast
  funnel-fixture.md           the staged numbers + the 6 leak incidents with owners
  market-fixture.md           the staged competitor ads (Apify + Meta Ad Library) + angle research
  integrations.md             the stack map: which tool each part maps onto, Claude Code / Hermes runtimes
  decisions-log.md            the standing rules the system operates under
directives/                   one SOP per skill (11)
.claude/skills/               one skill per directive (11)
executions/                   build_leak_map.py, route_work.py, write_owner_report.py
```

## Runtime and the stack

The same eleven skills deploy two ways, matching the two delivery routes. For an AI-native buyer
they install into the buyer's own **Claude Code** as a System Pack (this repo is that pack in
reference form). For a buyer who wants the paid-ads role handled without operating the AI layer,
the identical skills deploy into **Hermes**, the autonomous AI-Employee runtime: Hermes runs the
pipeline on a schedule behind a clean owner surface with approvals and logs, while the same
`approval-gate` still holds every edge action. The runtime changes; the directives, the boundary,
and the one-verb-per-skill ownership map do not.

Every tool the system would touch in a live build is named in `context/integrations.md` (Meta,
Apify + Meta Ad Library, Vercel, GoHighLevel, Cal.com, Twilio, Creatify, Meta CAPI). None of it is
wired here; each named write surface is exactly what `approval-gate` would hold.

To see it run, from the repo root: `py executions/build_leak_map.py` prints the funnel and the
leaks; `py executions/write_owner_report.py` prints a prepared owner report with every action
labelled honestly (approved, sent, proposed, awaiting).

## About me

I build owned AI systems that generate and convert pipeline for service businesses. This is one
of a set of reference repos that companion my portfolio demos, each one the actual system behind
a demo video rather than a slide about it.

LinkedIn: https://www.linkedin.com/in/shamas-hamad-2830b0207
