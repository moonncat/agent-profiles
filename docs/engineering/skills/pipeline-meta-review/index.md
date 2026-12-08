# pipeline-meta-review

> Second-order review of the delivery pipeline: sensor-based assessment → minimal rule evolution (TTL / hit counts / self-terminating circuit breakers).
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Improves the *rules* of the first-order loop (development, testing, ticket flow, merging). Each review round reads sensor data from the ticket ledger, checks trigger criteria, and proposes **at most one** rule change — with a TTL and hit counter so rules — and the loop itself — expire when they stop earning their keep.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Closed-loop control (2nd order) | Rules without a review loop go stale; reviews without sensors are feelings |
| Goodhart | Verdicts come from counted sensor data only — "it feels smoother" is not evidence |
| Entropy accounting | A rules ledger that only grows is a new entropy source: TTL + hit counts + retirement |
| Anti-overshoot | At most one rule change per round; zero-output rounds are legitimate |

## The loop (5 steps)

1. **Sense** — snapshot metrics from the ticket ledger (cycle time, rework rate, dispatch lag, stale, CI red rate)
2. **Compare** — health lines + trigger criteria (same problem ≥2×, bypassed gate, oscillation)
3. **Decide** — at most one proposal (hard gate > automated check > rule revision/deletion)
4. **Act** — only after the ruling lands; the carrier is a skill section, gate, or template
5. **Record** — ledger row (TTL, hits) + round log

Circuit breakers: 2 empty rounds → propose slower cadence; 6 months zero hits → propose retiring a rule; the loop itself proposes to stop when it stays useless.

## Why it fits this repo

Every other skill here hardens one layer of the first-order loop; this one keeps those hardenings honest — evolving rules with measurements instead of accumulating them.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/pipeline-meta-review/SKILL.md) — loop contract, trigger criteria, ledger & breakers; `references/` carries the sensor contract, review-round prompt template, and ledger template
- [Double-loop control diagram](../../index.md#control-model) — how the first-order and second-order loops connect (domain page)
