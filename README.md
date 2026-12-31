# High Agency

Goal-first coding guidance for AI coding harnesses. One set of skills, packaged for Claude Code, Codex, and Google Antigravity, and installable as plain Agent Skills anywhere else.

Current version: **0.18.0**

## What it does

High Agency trusts the model. It does not prescribe how to explore, plan, write, or test. It states:

- **what done looks like**: the requested behavior exists and was seen working on fresh evidence, the change is the size of the request, and the report says what is still open;
- **which judgment calls belong to the model**: ambiguity, process, proof, and when to bring in another model or agent;
- **the few lines that do not move**: never weaken a check to get a pass, never touch changes that were in the tree before the task, never claim a model or check ran without evidence.

Where the harness supports hooks, a small guard holds each task to its own stated scope and evidence: it tracks the git baseline, denies an identical verification rerun that cannot add evidence, compares the final diff with the scope the model predicted, and bounds autonomous continuation.

## Install

| Harness | Install | What you get |
|---|---|---|
| Claude Code | `/plugin marketplace add Ssojux2/high-agency`, then `/plugin install high-agency@high-agency` | skills, six role agents, hooks, `/high-agency:doctor` |
| Codex | `codex plugin marketplace add Ssojux2/high-agency`, then install **high-agency** from `/plugins` and trust its hooks | skills, hooks, model-catalog helper |
| Google Antigravity | clone this repository, then `agy plugin install ./high-agency/hosts/antigravity` | skills, six role agents, hooks |
| Any harness that reads Agent Skills (Cursor, Gemini CLI, Copilot, OpenCode, …) | `npx skills add Ssojux2/high-agency --skill high-agency-coding --skill high-agency-unit --skill bounded-autonomy` | the three shared skills, without hooks or bundled roles |

### Switching from a per-harness repository

The per-harness repositories publish a marketplace with the same name, `high-agency`, so remove the old one before adding this one:

```bash
# Claude Code
claude plugin uninstall high-agency@high-agency
claude plugin marketplace remove high-agency
claude plugin marketplace add Ssojux2/high-agency
claude plugin install high-agency@high-agency

# Codex (then review and trust the hooks again in /plugins)
codex plugin remove high-agency@high-agency
codex plugin marketplace remove high-agency
codex plugin marketplace add Ssojux2/high-agency
codex plugin add high-agency@high-agency
```

Start a new session after installing so skills, agents, and hooks are loaded. Hooks need Python 3.10+ on the PATH the harness inherits; each harness's own README under `hosts/` has the exact launcher requirement.

The Claude Code and Codex installs were exercised from this repository's root marketplaces with Claude Code 2.1.358 and Codex 0.180.0, and the skills CLI lists the shared skills from the repository root. The Antigravity path follows the layout of the standalone Antigravity repository and has not been run against an `agy` CLI.

## The skills

| Skill | Says |
|---|---|
| `high-agency-coding` | What done looks like, the judgment that is the model's, and the three commitments the guard reads (activation, the five-line preflight with its `Impact:` line, and leaving that line standing). |
| `high-agency-unit` | What a finished unit of code is, what each kind of unit has to show, its T1–T4 difficulty tier, and the five-line unit report. |
| `bounded-autonomy` | The goal of each pass, when to stop, and the continuation marker. |
| `high-agency-doctor` | Read-only diagnosis of an installation's guard and routing (per harness). |

The first three are identical on every harness. Only one file differs: `high-agency-coding/references/model-routing.md`, which lists the models and roles that harness actually offers.

## Models

Routing is written against families and tiers, not release IDs, so it follows new models without an update. Reviewed on 2026-12-31:

| Harness | Cheap and fast | Everyday coding | Strong reasoning | Frontier |
|---|---|---|---|---|
| Claude Code | `haiku` → Haiku 5.5 | `sonnet` → Sonnet 5.6 | `opus` → Opus 5.6 | `fable` → Fable 5.2 |
| Codex | Luna → GPT-6 Luna | Sol → GPT-6.2 Sol | Astra → GPT-6.3 Astra | Astra at higher effort |
| Antigravity | `flash_lite` → Gemini 3.5 Flash-Lite | `flash` → Gemini 4 Hydrogen (High) | `pro` → Gemini 4 Hydrogen (XHigh) | `pro` |
| Any other | whatever the harness offers | | | |

These are snapshots. Each routing reference tells the model to trust what the running harness reports over the table.

## Repository layout

```text
skills/                              shared guidance, harness-neutral: the source of truth
roles/                               shared role prompts (scout, verifier, builder, planner, advisor, deep-critic)
hosts/<harness>/adapter/             what only that harness needs: manifest, hooks, routing reference,
                                     role frontmatter, doctor
hosts/<harness>/plugins/high-agency/ generated plugin: skills + roles + adapter
hosts/<harness>/{tests,scripts,docs,evals}
                                     that harness's regression suite, validators, and evaluation material
scripts/build.py                     assembles the plugins and checks they are up to date
.claude-plugin/, .agents/plugins/    root marketplaces for Claude Code and Codex
```

Apart from `adapter/`, each `hosts/<harness>/` directory is laid out exactly like that harness's mirror repository. The mirrors stay installable and carry the identical plugin, but changes land here first:

| Harness | Mirror |
|---|---|
| Claude Code | [Ssojux2/high-agency-claude-code](https://github.com/Ssojux2/high-agency-claude-code) |
| Codex | [Ssojux2/high-agency-codex](https://github.com/Ssojux2/high-agency-codex) |
| Google Antigravity | [Ssojux2/high-agency-agy](https://github.com/Ssojux2/high-agency-agy) |

## Development

Edit guidance in `skills/` and `roles/`, and harness specifics in `hosts/<harness>/adapter/`. Never edit a generated `plugins/high-agency/` directory.

```bash
python scripts/build.py            # regenerate every plugin
python scripts/build.py --check    # fail if a committed plugin is stale
python -m unittest discover -s tests
python -m unittest discover -s hosts/claude-code/tests
python -m unittest discover -s hosts/codex/tests
python -m unittest discover -s hosts/antigravity/tests
```

To publish a harness to its standalone repository, mirror it into a checkout:

```bash
python scripts/build.py --export claude-code ../high-agency-claude-code
```

Adding a harness means adding `hosts/<name>/adapter/` with a manifest, a `skills/high-agency-coding/references/model-routing.md`, and whatever hook wiring the harness supports.

## What is and is not established

The hooks are covered by each harness's regression suite, and the instruction-contract tests feed the skills' own preflight example and continuation marker to the hook parsers, so the guidance cannot drift from what the hooks read. Plugin loading and hook delivery were checked against real Claude Code and Codex clients without model inference.

Whether goal-first guidance produces better results than the earlier step-by-step playbooks is not established. That needs the scenarios under each harness's `evals/` run with matched models and budgets.

## License and attribution

MIT. Parts of the guidance are independently worded adaptations of the `pstack` plugin in `cursor/plugins` and of the Karpathy-inspired community guidelines; see [unit-craft](skills/high-agency-unit/references/unit-craft.md) and [direction examples](skills/high-agency-coding/references/coding-principles.md) for pinned sources.
