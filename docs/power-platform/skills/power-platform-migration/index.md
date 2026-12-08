# power-platform-migration

> Migrate Power Platform apps & flows to code stacks: **six-stage factory, baseline reconciliation, evidence-based acceptance.**
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

The entry skill of the Power Platform domain — the full migration pipeline from inventory to acceptance, with 10 reference playbooks that carry the detail (REAs, architectures, gates, checklists, decision tree, agent loops, conventions, platform constraints).

## Theory → rules (summary)

| # | Theory | Rule |
|---|---|---|
| R1 | Test oracle theory | The pre-migration system baseline is the single truth; acceptance = "implementation vs baseline" |
| R2 | Characterization tests (Feathers) | Record golden samples before rewriting; no samples → never claim "behavior preserved" |
| R3 | Server-side authorization (OWASP) | Authz decisions live in the API layer; permission matrix generates tests cell by cell |
| R4 | Goodhart's law | Sensors (gates/thresholds/assertions) are read-only; lowering them is a forbidden move |
| R5 | MAPE-K closed loops | Every action belongs to a loop; conclusions without measurements are not sensing |
| R6 | Subtract before add | The retirement list ranks equal to the migration list |
| R7 | Rebuild, not lift-and-shift | Data stays; everything else is rebuilt |
| R8 | Knowledge externalization | Rulings and fix experience must land in the repo — or the work is wasted |

## Workflow (six gated stages)

`0 identity/refdata → 1 baseline extraction → 2 classification → 3 skeleton + conventions → 4 ticket-driven implementation → 5 baseline-driven QA`

Failure always falls back one stage (no contract on paper → no coding; standards undecided → no implementation).

## Stop criteria

Written down, never by feel: no `COVERED` without `file:line`/executed-case evidence · golden samples pass or differences registered · parity/wired split annotated per item · `decision_pending` cleared or escalated · rollback plan rehearsed.

## Read the source

- [SKILL.md (Chinese)](../../../src/power-platform/skills/power-platform-migration/SKILL.md)
- [References index](../../index.md#skill--references) — 11 playbooks
