# Oracle Taxonomy — type definitions and applicability conditions

Seven oracle types. Every `oracle-spec.yaml` declares exactly one `type`.
Choosing the wrong type is a skill defect: the type determines which fields are
required and which failure classes are expected.

---

## 1. `specification`
**Definition** — An authoritative, precise specification exists (requirement clause, API contract, standard); correctness is directly assertable.
**Applicable when** — expected output can be written as a deterministic expression over externally visible behavior.
**Required beyond base** — `expected.kind: assertion`, `expected.expr`.
**Example** — `resp.status == 400 && resp.error_code == 'INSUFFICIENT_FUNDS'`
**Misuse** — using it when no authoritative spec exists (you are then guessing values → anti-pattern #4).

## 2. `metamorphic`
**Definition** — The exact output is hard to judge, but relations between input changes and output changes are precisely known (metamorphic relations).
**Applicable when** — no precise oracle for individual outputs; domain gives invariance/equivariance relations (e.g. pagination: doubling page size halves page count; sorting: permuting input doesn't change sorted output).
**Required beyond base** — `expected.kind: relation`, at least one relation expression.
**Example** — `f(x) == f(permute(x))` for a sort; `total(page=2*size) == total(page=size)`.
**Misuse** — smuggling absolute-value assertions in; if absolute values are knowable, use `specification`.

## 3. `differential`
**Definition** — Correctness is judged by comparison against a reference: another implementation, an old version, or a parallel chain.
**Applicable when** — a trusted reference exists and both sides can run on identical inputs.
**Required beyond base** — reference declaration (which implementation/version/chain is the comparator).
**Example** — new pricing engine vs. legacy engine on a replayed input set.
**Misuse** — the reference is not trusted (both sides may share the same bug); declare reference provenance.

## 4. `property`
**Definition** — Correctness is an invariant that must hold: idempotency, monotonicity, conservation, round-trip consistency.
**Applicable when** — the requirement expresses a law, not a value.
**Required beyond base** — `invariants` non-empty, `expected.kind: assertion|relation`.
**Example** — `balance_after_rollback == balance_before`; `decode(encode(x)) == x`.
**Misuse** — properties too weak to catch real defects (e.g. "response is not null") → assertion-free smoke, refuse.

## 5. `derived_baseline`
**Definition** — Regression oracle: current behavior is captured as a baseline; the test only guards against unintended change ("no degradation").
**Applicable when** — trusted history exists and the requirement is explicitly "don't change behavior", not "behavior is correct".
**Required beyond base** — `baseline_source`, `expiry` (no immortal baselines).
**Example** — snapshot of API response shapes pinned until `expiry`.
**Misuse** — treating the baseline as the definition of correctness; it freezes existing defects into the standard answer (anti-pattern #2). A baseline is a change alarm, not truth.

## 6. `rubric`
**Definition** — Output quality is inherently judged on a scale (LLM text, human-facing content); judgment is structured, not free-form.
**Applicable when** — natural language or subjective quality is the output.
**Required beyond base** — `schema_ref`, `allowed_values`; pairwise comparison preferred over absolute scoring.
**Example** — answer quality scored 1–5 against a rubric schema with pairwise A/B comparison.
**Misuse** — asking an LLM for exact field values (anti-pattern #4); rubric scores are never exact-value oracles.

## 7. `statistical`
**Definition** — Output is non-deterministic; correctness is a distributional claim within tolerance over repeated runs.
**Applicable when** — sampling, randomness, timing, or model inference makes single-run judgment meaningless.
**Required beyond base** — `tolerance`, `sampling` (`runs`, `aggregation`).
**Example** — `median latency over 30 runs <= 200ms ± 5%`.
**Misuse** — no tolerance or sampling → refuse (hard constraint #6); tolerances widened after the fact to make failures pass → sensor tampering, treat as S1 process defect (QA §10.3).

---

## Selection summary

| Question | Type |
|---|---|
| Authoritative spec + exactly assertable? | `specification` |
| Relations knowable, absolute values not? | `metamorphic` |
| Trusted comparator exists? | `differential` |
| Requirement is a law/invariant? | `property` |
| "Don't change" with trusted history? | `derived_baseline` |
| Natural language / subjective quality? | `rubric` |
| Non-deterministic output? | `statistical` |

Decision procedure: `references/decision-tree.md`.
