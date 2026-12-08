# Failure Classification — five classes, one label per failure

Every test failure gets exactly one class. The class decides where the fix goes;
misclassification is how pipelines rot.

| Class | Meaning | Fix lands in |
|---|---|---|
| `product_defect` | The implementation genuinely violates the requirement | Product code (DEV Agent) |
| `oracle_defect` | The oracle itself is wrong or malformed (bad expr, schema mismatch, wrong type) | This skill — revise the oracle spec |
| `env_flake` | Infrastructure/transient failure; the product may be fine | Environment / retry policy / quarantine |
| `baseline_stale` | The baseline expired or drifted; comparison no longer meaningful | This skill — refresh or retire baseline |
| `spec_ambiguity` | The requirement cannot decide pass/fail (Gate 0 leakage) | BA/PO — clarify the criterion |

## Precedence (first match wins)

1. **Explicit class marker** in the log/metadata (`class=<name>` or structured `failure_class` field) — validate against the five classes, use it.
2. **`spec_ambiguity`** — "ambiguous", "unclear requirement", "missing acceptance criterion", oracle references an unresolved clarification.
3. **`oracle_defect`** — `schema_mismatch`, "oracle validation failed", malformed `expected`, unparseable oracle spec.
4. **`baseline_stale`** — "baseline expired", `baseline_expiry` in the past, missing `baseline_source`.
5. **`env_flake`** — timeout, connection refused/reset, DNS, browser/device crash, 502/503/504, or `retry_succeeded: true`.
6. **Default → `product_defect`** (confidence 0.5, flagged for manual review — never silently).

Rationale for the order: a broken contract of judgment (1–4) invalidates the run's meaning before transient noise (5) is even considered; a default is a *suspicion*, not a verdict.

## Routing rules (non-negotiable)

- `oracle_defect` and `baseline_stale` **feed back into this skill** (revise spec / refresh baseline) and must **not** count toward the product defect rate (QA §6.3 `root_cause_class: test_gap` analog).
- `env_flake` cases enter quarantine per QA §9 flaky governance; "passed on rerun" is never a release basis.
- `spec_ambiguity` reopens Gate 0: return to BA with the ambiguity list; the criterion is not decidable yet.
- Only `product_defect` creates a product defect ticket with severity grading per QA §8.

## Signal catalog (used by scripts/classify_failure.py)

| Signal | Class | Confidence |
|---|---|---|
| explicit marker / structured field | as marked | 0.95 |
| ambiguous / unclear requirement | `spec_ambiguity` | 0.85 |
| schema_mismatch / oracle validation error | `oracle_defect` | 0.85 |
| baseline expired / source missing | `baseline_stale` | 0.85 |
| timeout / connection / crash | `env_flake` | 0.70 |
| retry_succeeded: true | `env_flake` | 0.85 |
| plain assertion failure on validated oracle | `product_defect` | 0.70 |
| no signal matched | `product_defect` (default) | 0.50 |

## Examples

- Transfer test fails: `resp.error_code == 'INSUFFICIENT_FUNDS'` got `'INTERNAL'` on a validated oracle → `product_defect`.
- Same test errors with `KeyError: 'error_code'` while the contract requires it → `oracle_defect` (spec's expr references a field the contract doesn't define — or the schema drifted; either way the *judgment* is broken).
- P95 latency assertion fails with `baseline expired 2026-09-01` → `baseline_stale`.
- Run times out at 30s, rerun passes → `env_flake` (quarantine; not "green").
- Verdict field reads "should probably reject the transfer somehow" → `spec_ambiguity`.
