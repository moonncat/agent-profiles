# auditable-testing

> Auditable test delivery: **case design → test code → step-level evidence → consolidated report.**
> Source document (SKILL.md) is Chinese; this page is the English overview.

## One-line stance

A screenshot is evidence; an assertion is the oracle. Every step must leave a triple — *what was done (test_data) / what was expected (expected) / what was proven (assertion + screenshot)*. Missing any corner ⇒ the case verdict is `BLOCKED`, never `PASS`.

## Theory → rules (summary, aligned to QA AGENTS.md R-01..R-10)

| Rule | Landing |
|---|---|
| R-01 verifiability | Step `expected` must be decidable; otherwise return to PO, never self-interpret |
| R-02 test oracle | Only assertions judge; screenshots are evidence; `human_judgement` carries confidence + review advice |
| R-03 coverage | Report must state `ac_not_verified` (required, never omitted) |
| R-04 risk-driven | `business_consequence` required per case; unanswerable ⇒ out of regression |
| R-10 meta-evaluation | Verdicts computed mechanically by `generate-report.mjs`; re-runs never merge into the original verdict |

## Workflow (4 phases)

1. **Case design** → `cases/T-XXXX.yaml` (steps with test_data/expected/oracle)
2. **Test code** → `tests/T-XXXX.spec.ts` (steps 1:1 with the yaml, wrapped by `step()`)
3. **Execute & collect** → `evidence/<run>/` (run.json + per-case JSON + step screenshots; immutable once written)
4. **Merge report** → `report/report.html` (self-contained, base64 screenshots) + `report.md`

## Reproduction kit

| File | Role |
|---|---|
| `templates/test-case.yaml` | Case spec template (step-level evidence fields) |
| `templates/evidence-step.ts` | Step evidence helper (screenshot + data + assertion recording) |
| `scripts/generate-report.mjs` | Zero-dependency report generator — the only judge (R-10) |

## References

| File | Role |
|---|---|
| [`references/ui-ux-common-sense.md`](../../../src/quality-assurance/skills/auditable-testing/references/ui-ux-common-sense.md) | UI/UX business-common-sense anti-patterns → auditable criteria (40 items: data display, forms, feedback, errors, scale, state, permissions, i18n/a11y) |

## Read the source

- [SKILL.md (Chinese)](../../../src/quality-assurance/skills/auditable-testing/SKILL.md)
