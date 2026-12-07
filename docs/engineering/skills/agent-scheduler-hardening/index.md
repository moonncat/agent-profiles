# agent-scheduler-hardening

> Reliability contract for agent task schedulers: budget consistency, kill evidence, artifact hygiene, overlap reading.
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Hardens the scheduler that drives L executors and command tasks: every wait has a budget, every kill leaves evidence, every write has a cleanup. Without these three, the run history stops being a sensor.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Closed-loop control | Internal wait budgets must stay below the external hard-kill ceiling — or designed fallbacks never fire |
| Forensics | A hard kill must record partial output, or the failure can never be classified |
| Entropy accounting | Run-state artifacts need capacity caps + cleanup triggers; state never enters version control |
| Serial semantics | `overlap = skip` is normal throttling, not a fault — read the previous run state before alarm |

## Core contract

| Layer | Meaning | Constraint |
|---|---|---|
| Single wait cap | One external call / gate wait | < whole-run budget |
| Whole-run budget | Wall clock of one run | ≤ hard-kill ceiling − safety margin |
| Hard-kill ceiling | External watchdog | Evidence must be written before it fires |

## Why it fits this repo

The engineering domain's AGENTS.md requires every action to belong to a closed loop; this skill makes the scheduler's own loop trustworthy — its run history is the sensor everything else depends on.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/agent-scheduler-hardening/SKILL.md) — budget consistency, kill-evidence archive, artifact hygiene, overlap reading; plus `references/` script contracts
