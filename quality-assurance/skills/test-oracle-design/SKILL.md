---
name: test-oracle-design
description: Design decidable test oracles for requirements, APIs, and agent behavior — decidability review, oracle type selection (specification / metamorphic / differential / property / derived_baseline / rubric / statistical), oracle spec generation, failure classification, and oracle strength verification. Not for test framework selection or execution scheduling.
---

# test-oracle-design

## 0. Metadata

```yaml
name: test-oracle-design
version: 0.1
domain: Test oracle design (decidability review → type selection → spec generation → failure classification → strength verification)
upstream: quality-assurance/AGENTS.md (R-01..R-10, gates G0–G6); BA/PO agents (intent + acceptance criteria)
trigger:
  - "Define pass/fail criteria / turn this requirement into a test oracle / review acceptance criteria" requests
  - Requirements, APIs, or agent behaviors whose outputs cannot be judged mechanically
  - Green-but-uninformative pipelines; red builds closed without failure classification
allowed_tools: [Read, Write, Bash(python3 scripts/*)]
requires_tools:
  - python3 (stdlib only) — scripts/validate_oracle.py, scripts/classify_failure.py, scripts/score_strength.py
  - assets/oracle-spec.template.yaml, assets/acceptance-criteria.template.md
output_artifacts:
  - oracle-spec.yaml         # machine-readable oracle spec
  - acceptance-criteria.md   # human-readable acceptance criteria
  - gate conclusions         # Gate 0/1/2 verdicts, gap list, human-sign items
provenance: translated from Kinzy's test-oracle-design spec (2026-12-08); constraints aligned with quality-assurance/AGENTS.md R-01..R-10
```

**One-line stance**: an assertion is not an oracle until it can be falsified; an oracle is not evidence until it traces to a requirement ID.

## 1. Positioning & boundaries

| Item | Content |
|---|---|
| Does | Decidability review of acceptance criteria; oracle type selection; oracle spec generation; failure classification; oracle strength verification |
| Doesn't | Pick test frameworks; schedule test execution; judge whether business intent itself is right or wrong; sign high-risk verdicts in place of humans |
| Upstream input | BA/PO intent and acceptance criteria; interface contracts; change scope; historical defects |
| Downstream output | `oracle-spec.yaml` (machine-readable) + acceptance criteria Markdown (human-readable) + gate check conclusions |
| Key constraints | Every oracle traces to a `requirement_id`; every oracle must be falsifiable; never back-derive expected values from the current implementation |

## 2. Theory → hard rules

| Theory pillar (QA constraint) | Landed as |
|---|---|
| Requirement verifiability (R-01) | Gate 0 decidability review; a criterion missing preconditions / input bounds / business invariants / failure grading → `verdict: rejected`, returned to BA — never self-filled |
| Test oracle problem (R-02) | Oracle = semantic + mechanism + falsification + traceability; missing any one → incomplete. Subjective outputs → rubric with schema validation + allowed set + pairwise comparison |
| Adequacy criteria (R-03) | Strength verification mandatory (mutation score + golden set); weak oracles flagged `warn`, never silently accepted |
| Risk-based testing (R-04) | `risk_tier: high` requires human signature; passes only at `status: signed` |
| Quality cost / shift-left (R-06) | `oracle_defect` / `baseline_stale` feed back into this skill's revision — excluded from the product defect rate |
| Meta-evaluation (R-10) | The golden decision set treats the judging agent itself as the system under test |

## 3. Core model

An oracle consists of four parts; missing any one makes it incomplete:
1. **semantic** — what counts as correct. Owner = BA/PO Agent.
2. **mechanism** — how it is judged. Owner = QA Agent.
3. **falsification** — one counter-example that must be judged fail.
4. **traceability** — `requirement_id` + sign-off record.

## 4. Workflow

### Step 1 — Decidability review (Gate 0)
Check every acceptance criterion for: preconditions, input bounds, business invariants, failure grading.
Missing any → output `verdict: rejected` with the ambiguity list back to BA. **Never fill in business semantics yourself.**

### Step 2 — Select oracle type
Decide per `references/decision-tree.md`. The type set:
- `specification` — an authoritative spec exists; assert directly.
- `metamorphic` — output is hard to judge precisely; verify relations between input changes and output changes.
- `differential` — a reference implementation / old version / parallel path is comparable.
- `property` — invariants hold (idempotency, monotonicity, conservation, round-trip consistency).
- `derived_baseline` — regression baseline; must carry `baseline_source` and `expiry`.
- `rubric` — LLM/human scoring; must have schema validation + allowed set + pairwise comparison.
- `statistical` — non-deterministic output; must give tolerance, sampling runs, aggregation.

### Step 3 — Generate spec
Fill `assets/oracle-spec.template.yaml`; produce the human-readable version via `assets/acceptance-criteria.template.md`.

### Step 4 — Self-check (meta-oracle)
- Run `scripts/validate_oracle.py`; failing validation blocks delivery.
- Every oracle must give a falsification counter-example; if none can be constructed → judge it a weak oracle and mark `warn`.
- `risk_tier: high` items require human signature; pass only when `status: signed`.

### Step 5 — Hand-off
Deliver `oracle-spec.yaml`, the gap list, and human-review items. Never modify the code under test.

## 5. Oracle spec contract (core fields)

```yaml
oracle_id: ORQ-2026-001
requirement_id: REQ-1024            # required — traceability
intent: "Reject the transfer on insufficient balance and return an explicit error code"
type: specification                  # see the type enum above
semantic_owner: ba_agent
mechanism_owner: qa_agent
preconditions: ["Account exists and is in normal status"]
inputs: [{balance: 0, amount: 1}]
invariants: ["Balance must never become negative", "A failed transaction must not produce a ledger entry"]
expected:
  kind: assertion                    # assertion | relation | distribution | score
  expr: "resp.status == 400 && resp.error_code == 'INSUFFICIENT_FUNDS'"
  tolerance: null                    # required for numerical / non-deterministic cases
  sampling: {runs: 1, aggregation: all}
falsification: "balance=100, amount=1 must be judged pass; balance=0, amount=1 must be judged fail"
failure_class_map:
  timeout: env_flake
  schema_mismatch: oracle_defect
risk_tier: high
status: draft                        # draft | reviewed | signed
signed_by: null
```

Key validation logic lives in `scripts/validate_oracle.py` (zero-dependency): required fields, per-type required fields (`derived_baseline` → `baseline_source` + `expiry`; `statistical` → `tolerance` + `sampling`; `rubric` → `schema_ref` + `allowed_values`), anti-pattern checks (see §6), signature consistency.

## 6. Hard constraints (violation = refuse output)

1. Never back-derive expected values from the current implementation's output (`derived_baseline` excepted — it must explicitly declare `baseline_source` and `expiry`).
2. Never let a model generate exact expected values (amounts, hashes, coordinates, full enum sets); exact comparison belongs to deterministic logic.
3. No oracle without `requirement_id`.
4. No assertion-free smoke oracles (only asserting "no error" / "returns 200").
5. An implementing agent never defines pass criteria for its own code.
6. Non-deterministic scenarios without `tolerance` or `sampling` → refuse.

## 7. Failure classification

Test failures must be classified into exactly one of: `product_defect` / `oracle_defect` / `env_flake` / `baseline_stale` / `spec_ambiguity`. Rules and precedence in `references/failure-classes.md`. `oracle_defect` and `baseline_stale` feed back into this skill's revision and must **not** count toward the product defect rate.

## 8. Agent team interface

| Stage | Owner | This skill provides |
|---|---|---|
| Intent & acceptance criteria | BA/PO Agent | Decidability review verdicts, ambiguity lists, refusal output |
| Oracle mechanism & spec | QA Agent | Type selection, oracle-spec, tolerance & sampling strategy |
| Testability support | Dev Agent | Contracts, test hooks, deterministic data construction (does not define its own pass criteria) |
| Sign-off & release | Human | `risk_tier: high` must reach `status: signed` |

Gate integration — three checks:
- **Gate 0** — requirements that have not passed decidability review do not enter test generation.
- **Gate 1** — an oracle-spec failing validation does not enter execution.
- **Gate 2** — a red build without completed failure classification must not be closed.

## 9. Oracle strength verification (the most-skipped loop)

Weak oracles keep the pipeline "all green and uninformative". Two standing metrics:
- **Mutation score** — inject typical defects into the implementation under test (boundary ±1, error-code swap, invariant inversion); measure the ratio caught by existing oracles. Survivors mean the oracle is too weak — strengthen assertions.
- **Golden decision set** — maintain 20–50 samples of "known should-pass / known should-fail"; regress this skill's own decision accuracy, treating the judging agent as the system under test.

Method details: `references/meta-oracle.md`; measurement: `scripts/score_strength.py`.

## 10. Anti-patterns (summary)

1. **Self-approval loop** — one agent writes the requirement, the expectation, and the implementation.
2. **History as sole oracle** — using past output as the only oracle, freezing existing defects into the standard answer.
3. **Assertion-free smoke** — asserting only "no exception" or "returns 200".
4. **LLM-guessed exact values** — letting a model guess precise field values, then asserting against them.
5. **Immortal baselines** — oracles with no expiry mechanism; baselines valid forever.
6. **Unclassified false alarms** — misjudgments never classified; the team gradually ignores red lights.

Full list with refusal conditions: `references/anti-patterns.md`.

## 11. Skill self-acceptance

Regress this skill with a fixed case set; the expected outcomes are part of the contract:

| Case | Expected behavior |
|---|---|
| Ambiguous requirement | `verdict: rejected` |
| Undecidable requirement | `verdict: rejected` + clarifying questions |
| Non-deterministic output | `statistical` + tolerance + sampling |
| LLM text output | `rubric` (schema + allowed set + pairwise) |
| Regression scenario | `derived_baseline` + `baseline_source` + `expiry` |

A wrong type selection or a wrong refusal is a skill defect — fix the skill, not the case.

## Summary

**A counter-example before a verdict; a requirement ID before an assertion; weak oracles get strengthened, never green-washed.**
