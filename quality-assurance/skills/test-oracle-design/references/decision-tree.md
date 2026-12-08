# Oracle Type Decision Tree

```
Is there an authoritative spec (requirement / contract / standard)?
├─ YES → Can the expected output be compared exactly?
│        ├─ YES → specification
│        └─ NO → Is it a numerical tolerance question?
│                 ├─ YES → statistical   (tolerance + sampling + aggregation)
│                 └─ NO  → Is it a structural relation?
│                          ├─ YES → property      (invariants)
│                          └─ NO  → metamorphic   (relations between I/O changes)
└─ NO → Is there a reference implementation / old version / parallel chain?
         ├─ YES → differential
         └─ NO → Is trusted historical output available AND the goal is only "no degradation"?
                  ├─ YES → derived_baseline  (baseline_source + expiry, both mandatory)
                  └─ NO → Can only relations, not absolute values, be described?
                           ├─ YES → metamorphic
                           └─ NO → Is the output natural language / subjective quality?
                                    ├─ YES → rubric  (schema_ref + allowed_values + pairwise)
                                    └─ NO → STOP. The requirement is not decidable yet.
                                            → Gate 0: `verdict: rejected` back to BA
                                            with clarifying questions. Never invent an oracle.
```

## Tie-break rules (in order)

1. **Precision beats convenience** — if both `specification` and `derived_baseline` fit, take `specification`. A baseline is a change alarm, not truth.
2. **Composition is allowed** — one requirement may yield several oracles of different types; each gets its own `oracle_id` and traces to the same `requirement_id`.
3. **Non-determinism is a property of the output, not the test** — if runs disagree, you need `statistical` or `metamorphic` even when a spec text exists.
4. **Rubric is the last resort** — before accepting `rubric`, confirm no deterministic decomposition of the output exists (e.g. check structure/schema first, prose quality second).
5. **No branch → refuse** — reaching STOP is a valid and required outcome. An invented oracle is worse than no oracle.

## Worked examples

**Example A — "Transfer must fail with INSUFFICIENT_FUNDS when balance < amount"**
Authoritative spec? Yes. Exactly assertable (status + error code)? Yes → `specification`.

**Example B — "Search results should stay relevant after the ranking rewrite"**
Authoritative spec for "relevant"? No. Parallel chain (old ranking) replayable on same queries? Yes → `differential`.

**Example C — "The summarizer output must stay consistent"**
Exact output judgeable? No. Relation knowable (same input → semantically equal summary across reruns)? Yes → `metamorphic`; if phrasing quality is also judged → add a `rubric` oracle (separate `oracle_id`).

**Example D — "After this refactor, API responses must not change"**
Trusted history + only "no degradation"? Yes → `derived_baseline` with `baseline_source: run-2026-11-02#golden` and `expiry: 2027-03-01`.

**Example E — "The chatbot should give good answers"**
Not decidable as stated. STOP → `verdict: rejected` with clarifying questions: good by what rubric? against what audience? graded how?
