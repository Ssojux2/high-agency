# Model routing — any harness

Read this when a task may be better served by another model or agent than the current main thread. This is the harness-neutral edition: it bundles no roles and names no models, because it cannot know which ones your harness offers. The Claude Code, Codex, and Antigravity plugins replace this file with one that does.

## Goal

Spend each subtask on the cheapest model that can do it reliably, and put the strongest reasoning where one decision changes everything after it. The main thread stays the integrator and owns the result. Delegation has a cost (handoff, duplicated context, a second thing to verify), so it has to buy something: lower cost, a stronger view of the bottleneck, or real parallelism.

## Routes

The preflight's `Route` names the task's main bottleneck. Map each route to whatever your harness provides: a subagent, a cheaper or stronger model tier, or a higher reasoning effort.

| Route | Bottleneck | What answers it |
|---|---|---|
| `DIRECT` | none; the main thread is the right worker | current main model |
| `CHEAP DELEGATE` | broad read-only mapping, deterministic search, command and test reporting | the fastest, cheapest tier available |
| `BUILDER` | an isolated package where delegation saves context or runs in parallel | the everyday coding tier |
| `STRONG REASONING` | ambiguous architecture, a high-impact boundary, a root cause that decides the implementation | the strongest generally available tier, at high effort |
| `FRONTIER ESCALATION` | codebase-wide or long-horizon strategy, or reasoning that stronger attempts did not resolve | the frontier tier, if the harness has one |

If the harness offers no way to delegate or switch models, every route is `DIRECT`, and that is fine.

## Unit tiers

`high-agency-unit` grades a unit T1–T4. When a unit is delegated or escalated, the tier picks the writer.

| Tier | Writer |
|---|---|
| T1 mechanical | main thread; bulk edits can go to the everyday coding tier at low effort |
| T2 standard | main thread or the everyday coding tier |
| T3 hard | the strongest generally available tier, at high effort |
| T4 frontier | the frontier tier sketches types, signatures, invariants, and unit order; the units are then written at T2/T3 |

One T3 fact makes the whole unit T3; split a unit that mixes a hard core with mechanical bulk. A unit that fails at its tier moves up one, and one question goes to one tier at a time.

## A good handoff

A delegate starts cold. Give it the smallest packet that still lets it be right: the goal and the criteria it owns, the evidence it needs (facts kept apart from assumptions), its write boundary and limits, what to send back, and when to stop and return instead of exploring. A writing delegate also gets the Impact line and the path of `high-agency-unit/SKILL.md`, and returns the unit report.

Keep fan-out shallow: two concurrent delegates is the normal ceiling, and never two writers in the same files.

## Models and evidence

Model names remembered from training are not a catalog. Use the model list, tiers, and effort levels the running harness reports, respect user and admin pins, and never write a discovered version into configuration.

A requested model, the model the harness resolved, and the model that actually served the work are three different facts. Report only what the harness shows; anything else is UNVERIFIED. When a preferred model is unavailable, fall back once, then continue on the current main model and say so.
