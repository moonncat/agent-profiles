# Meta-Oracle — verifying oracle strength

A pipeline can be all-green and uninformative. Weak oracles never fail, so
passing tells you nothing. Two standing mechanisms keep oracles honest; both
treat the *judging process itself* as the system under test (QA R-10).

## 1. Mutation score ("does the oracle have teeth?")

Inject typical defects into the implementation under test, then check whether
the existing oracles catch them.

**Mutation operators (baseline set):**
- `boundary_plus_1` / `boundary_minus_1` — off-by-one at input/output boundaries
- `error_code_swap` — replace one error code / status with another
- `invariant_inversion` — negate a business invariant (e.g. allow negative balance)
- `comparator_flip` — `<` ⇄ `<=`, `==` ⇄ `!=`
- `constant_drift` — shift a numeric constant slightly (rounding, fees, limits)
- `exception_swallow` — catch and ignore an error path

**Metric** — mutation score = killed mutants / total mutants, reported per oracle
(`oracle_id` attribution via `killed_by`) and overall.

**Reading the result:**
- Surviving mutant = the oracle is too weak for that defect class → strengthen
  assertions (add expected fields, tighten expr, add invariant checks).
- An oracle with zero attributed kills or all survivors → weak oracle `warn`;
  it must not count toward coverage claims.
- If no oracle can ever catch a mutant class, that requirement has a coverage
  gap — record it in the acceptance report's `ac_not_verified`, don't hide it.

**Tooling** — `scripts/score_strength.py` consumes mutation results JSON and
outputs per-oracle scores + survivor gap list.

## 2. Golden decision set ("does the judge itself judge correctly?")

Maintain 20–50 samples with known ground truth: **known-should-pass** and
**known-should-fail** cases, spanning every oracle type in active use.

**Composition guidance:**
- ≥ 2 cases per type (one pass, one fail) — a type never exercised = untested skill path
- include one case of each refusal condition (ambiguous → rejected, undecidable → rejected + questions)
- include boundary failures (e.g. baseline exactly at expiry, tolerance exactly at limit)

**Metric** — decision accuracy = correct decisions / set size. Any mismatch is a
**skill defect** (fix the skill, not the case — see SKILL.md §11).

**Cadence** — run both mechanisms:
- after any change to this skill (files under `skills/test-oracle-design/`)
- when a failure class distribution shifts (e.g. `oracle_defect` rate rising = skill drift)
- at least once per release cycle on active projects

## 3. Thresholds and standing rules

| Metric | Target | On miss |
|---|---|---|
| Mutation score (per oracle) | 1.0 for high-risk; ≥ 0.8 otherwise | strengthen assertions or downgrade risk claim explicitly |
| Golden decision accuracy | 1.0 | skill defect — open fix before next delivery |
| Unclassified failures | 0 | Gate 2 blocks closure (anti-pattern #6) |

**Standing rule** — a weak oracle is reported as `warn`, never silently accepted,
and never counted as verified coverage. Green is not evidence; caught mutants are.
