# Anti-patterns and refusal conditions

Each anti-pattern lists: symptom → why it corrupts judgment → the refusal
condition (when this skill must refuse to produce output).

---

## 1. Self-approval loop
**Symptom** — the same agent writes the requirement, the expected values, and the implementation.
**Why corrupt** — errors become invisible: the oracle merely restates the implementation's intent, so the pipeline cannot fail meaningfully (QA §10.2 self-proof ban).
**Refuse when** — `mechanism_owner` and the implementation owner are the same agent with no independent review. Demand reassignment or human sign-off.

## 2. History as sole oracle
**Symptom** — captured past output is used as the only definition of correct.
**Why corrupt** — existing defects are frozen into the standard answer; the oracle validates "same as before", not "correct" (anti-pattern twin of immortal baselines).
**Refuse when** — a `derived_baseline` oracle is offered without `baseline_source` + `expiry`, or when the requirement claims correctness (not stability) while using baseline type.

## 3. Assertion-free smoke
**Symptom** — the only checks are "no exception thrown" or "returns 200".
**Why corrupt** — nearly every implementation passes; zero information, full green (QA R-03: coverage of *meaning*, not lines).
**Refuse when** — `expected.expr` reduces to no-error / bare-200 assertions (validated mechanically by `scripts/validate_oracle.py`).

## 4. LLM-guessed exact values
**Symptom** — a model is asked to produce precise expected values (amounts, hashes, coordinates, full enum sets), then assertions are built on them.
**Why corrupt** — the model's guess is laundered into ground truth; failures are uninterpretable (was the code wrong or the guess?).
**Refuse when** — `expected` for exact-value fields originates from generation, not from spec/contract/deterministic derivation. Exact comparison belongs to deterministic logic (hard constraint #2).

## 5. Immortal baselines
**Symptom** — baselines with no expiry; every historical snapshot stays valid forever.
**Why corrupt** — stale baselines accumulate, `baseline_stale` failures get misclassified as product defects, and the alarm stops meaning anything.
**Refuse when** — `derived_baseline` without `expiry`, or `expiry` already passed at delivery time.

## 6. Unclassified false alarms
**Symptom** — red builds retried or closed without failure classification; misjudgments never audited.
**Why corrupt** — the team's trust in red lights erodes; real defects get buried under noise (QA §12 guardrails).
**Refuse when** — asked to close a red build without a completed classification into the five failure classes (Gate 2).

---

## Consolidated refusal conditions (output `verdict: rejected` / refuse)

1. Acceptance criterion missing preconditions, input bounds, business invariants, or failure grading → reject, return to BA (Gate 0).
2. Oracle missing `requirement_id`, `falsification`, or type-required fields → refuse delivery.
3. Expected values back-derived from the current implementation (except declared `derived_baseline`) → refuse.
4. Exact expected values produced by a model → refuse.
5. Non-deterministic scenario without `tolerance`/`sampling` → refuse.
6. `risk_tier: high` without `status: signed` → do not mark passed; hold for human signature.
7. Implementing agent defining pass criteria for its own code → refuse.

Refusal output format: `verdict: rejected` + numbered ambiguity/constraint list + owning party. Never soften a refusal into "conditional pass".
