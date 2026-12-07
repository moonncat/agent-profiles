# headless-agent-guardrails

> Wedge protection and approval loops for unattended agent executors: hybrid approval, question governance, stuck-detection and self-healing, functional probes.
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Keeps a headless executor alive and accountable: routes tool approvals and agent questions through a fast decision loop, detects wedged sessions with measurable criteria (not vibes), and verifies config changes actually took effect via functional probes.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Closed-loop control | Every approval/question queue needs both a consumer and a timeout path — a queue without a consumer is a wedge |
| Sensor discipline | Stuck is declared by observable signals (idle time, pending approvals, heartbeat), never by feeling |
| Effective change | Config edits are not done until a functional probe proves the new behavior |
| Least surprise | Questions the agent can answer from context are auto-resolved; only genuine decision points reach the human |

## Wedge triage (summary)

| Signal | Meaning | Action |
|---|---|---|
| Long "using tool" with no output | Approval backlog or dead tool call | Inspect pending-approval queue first |
| Heartbeat alive, no progress | Executor loop stuck | Interrupt / abort, keep evidence |
| Config changed, behavior unchanged | Edit not effective | Run functional probe before reworking logic |

## Why it fits this repo

Unattended pipelines fail at the human-in-the-loop seams; this skill closes those seams so the first-order loop runs without silent stalls.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/headless-agent-guardrails/SKILL.md) — approval loop design, question governance, stuck criteria, probe recipes
