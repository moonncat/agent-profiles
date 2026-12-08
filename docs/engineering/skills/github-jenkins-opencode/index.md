# github-jenkins-opencode

> Issue-driven dual-repo delivery pipeline: comment state machine, gate lanes, idempotent dispatch, experience & lesson library.
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Wires git hosting (Gitea/GitHub issues + PRs), CI gates (Jenkins), and an AI coding executor into one unattended delivery loop: an issue comment advances the workflow state machine, gates decide merges, and the executor picks up work exactly once.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Closed-loop automation | The polling layer only detects and dispatches — never waits on the agent (fire-and-forget) |
| Idempotency | Dispatch dedupe keys must include kind + anchor, or a stale marker freezes the gate |
| Sensor discipline | Gate verdicts are read-only to executors; lowering thresholds is a forbidden move |
| Knowledge externalization | Every incident lands as a numbered pitfall (symptom → root cause → rule), reusable across repos |

## Workflow skeleton

1. **Discover** — new issues / new comments become tasks
2. **Classify** — REQ vs BUG workflows; machine directives (`review:` / `rework:` / `dispatch:`) drive stage transitions
3. **Dispatch** — one agent per profile at a time; session resume via gateway
4. **Gate** — CI lanes decide; two greens auto-merge
5. **Learn** — pitfalls and lessons written back into the skill library

## Why it fits this repo

It is the first-order delivery loop this repo's other skills plug into: agent-scheduler-hardening hardens its scheduler, headless-agent-guardrails guards its executor, pipeline-meta-review reviews its rules.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/github-jenkins-opencode/SKILL.md) — comment state machine, gate lanes, dispatch recipes, pitfall library
