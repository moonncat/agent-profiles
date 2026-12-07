# Power Platform Migration · 迁移工程

<div class="hero hero-slim" markdown="0">
  <div class="hero-inner">
    <h1 class="hero-title">Migration <span class="grad">engineering agent</span></h1>
    <p class="hero-sub">Migrate Power Platform estates (Canvas/MDA + Power Automate + Dataverse) to code stacks — with a baseline as the single truth and evidence as the only verdict.</p>
  </div>
</div>

## Four axioms

| # | Axiom | In practice |
|---|---|---|
| A | **Baseline is the single truth** (test oracle, not the database) | "Implementation vs baseline" reconciliation is the only acceptance basis |
| B | **Rebuild, not lift-and-shift** | Data stays; UI / logic / connections / permissions are rebuilt — retire first, add later |
| C | **Authorization lives in the backend** | Frontend show/hide is UX, not security; permission matrix generates tests cell by cell |
| D | **Closed loops are mandatory** | Every action belongs to a sense→compare→decide→execute→re-sense loop |

## What you get

<div class="stat-grid">
  <div class="stat-card reveal"><div class="stat-num" data-count="6">0</div><div class="stat-label">gated stages, factory model</div></div>
  <div class="stat-card reveal"><div class="stat-num" data-count="28">0</div><div class="stat-label">decision-tree crossroads (D1–D28)</div></div>
  <div class="stat-card reveal"><div class="stat-num" data-count="8">0</div><div class="stat-label">theory-sourced hard rules (R1–R8)</div></div>
  <div class="stat-card reveal"><div class="stat-num" data-count="10">0</div><div class="stat-label">reference playbooks in the box</div></div>
</div>

## Core method

1. **Baseline extraction (REA)** — static export parsing × dynamic usage evidence → intersection-point registry. Dead screens are retired, not migrated.
2. **Classification** — every flow/screen goes through the decision tree: plugin / backend service / keep / hybrid.
3. **Contract baseline + golden samples** — field/status/enum contracts and behavior samples recorded *before* any code.
4. **Evidence-based acceptance** — `COVERED / PARTIAL / GAP / DESCOPED`, every verdict anchored to `file:line` or an executed case. Dead code (implemented + unit-tested + zero call sites) is `PARTIAL`, not done.
5. **Agent execution loop** — shared knowledge base (markdown repo) + issues as the work-order trail + Jenkins gates (read-only to executors) + scheduled executors pulling ready tickets.

## Skill & references

| Document | Content |
|---|---|
| [SKILL.md](../src/power-platform/skills/power-platform-migration/SKILL.md) | Theory→rules (R1–R8), six-stage workflow, stop criteria, failure modes *(Chinese source)* |
| [00 Overview](../src/power-platform/skills/power-platform-migration/references/00-overview.md) | Principles, quick decisions (UI target / flow routing), glossary |
| [01 Migration process](../src/power-platform/skills/power-platform-migration/references/01-migration-process.md) | Six-stage factory + effort calibration |
| [02 REA & inventory](../src/power-platform/skills/power-platform-migration/references/02-rea-and-inventory.md) | Intersection registry, contract baseline, golden masters |
| [03 Target architecture](../src/power-platform/skills/power-platform-migration/references/03-target-architecture.md) | Decision engine, four-layer frontend, permission model |
| [04 Quality gates](../src/power-platform/skills/power-platform-migration/references/04-quality-gates.md) | Test layering, CI gates, parity audit |
| [05 Checklists](../src/power-platform/skills/power-platform-migration/references/05-checklists-and-templates.md) | Kick-off & per-flow checklists, templates |
| [06 Decision tree](../src/power-platform/skills/power-platform-migration/references/06-decision-tree.md) | D1–D28 crossroads with criteria and defaults |
| [07 Agent loop](../src/power-platform/skills/power-platform-migration/references/07-agent-execution-loop.md) | Knowledge base + issues + gates + executors, multi-lane |
| [08 Source tracing](../src/power-platform/skills/power-platform-migration/references/08-source-tracing.md) | Batch gap review: attribution triangle, dangling-reference scan, hidden-rule mining |
| [Conventions](../src/power-platform/skills/power-platform-migration/references/conventions.md) | Power Fx→Java/C# mapping, connector & resilience patterns |
| [Platform constraints](../src/power-platform/skills/power-platform-migration/references/platform-constraints.md) | Code-app limits, licensing, app-only boundaries (time-stamped) |

## Read the source

- Agent definition: [AGENTS.md](../src/power-platform/AGENTS.md) *(Chinese source)*
