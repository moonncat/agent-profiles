# opencode-orchestration

> Dispatch orchestration for the opencode executor: issue pickup, idempotent dispatch, unblocking, and exception recovery — key designs from dual-repo practice.
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Builds the scheduling layer between the issue board and an AI coding executor: who picks up which ticket, how work is dispatched exactly once, how blocked tickets are re-opened, and how the loop recovers from executor failures — all unattended.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Idempotent dispatch | Every dispatch records an anchor; re-triggering with the same anchor is safe by construction |
| Closed-loop control | Supervisor senses → compares → decides → acts on ticket state every tick; no open-loop interventions |
| Anti-storm | Retries carry backoff + jitter; dispatch and delivery loops have explicit saturation handling |
| Self-recovery | Exception classes map to recovery recipes (wedge → abort+redispatch, gate freeze → thaw with evidence) |

## Dispatch loop (summary)

1. **Pick up** — oldest actionable ticket first (by number, so old tickets never starve)
2. **Dedupe** — anchor check before every trigger
3. **Run** — one live session per lane; watch for wedges
4. **Unblock / recover** — documented recipes per failure class
5. **Close the loop** — evidence comments land back on the ticket

## Why it fits this repo

It is the orchestration brain of the first-order loop; its failure modes (double dispatch, wedge, gate freeze) are exactly what agent-scheduler-hardening and headless-agent-guardrails harden against.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/opencode-orchestration/SKILL.md) — pickup/dispatch/unblock/recover designs, spin-detection rules, orchestration pitfalls
