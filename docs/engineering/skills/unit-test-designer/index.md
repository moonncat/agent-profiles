# unit-test-designer

> Design & review Java/C# unit tests with **mutation score** as the primary sufficiency metric.
> Source document (SKILL.md) is Chinese; this page is the English overview.

## What it does

Turns test-sufficiency theory into a phased workflow that refuses to generate tests before intent is anchored — the exact place where LLM-generated tests lose most points.

## Theory → rules (summary)

| Theory | Rule in one line |
|---|---|
| Mutation testing | Sufficiency is measured by mutation score, never by coverage alone |
| Test oracles | Expected results are designed before cases (Phase 2 is the highest-value phase) |
| Intent vs mechanics | Two tracks: few intent-carrying cases + many machine-generated cases |
| Isolation & repeatability | Every case runs anywhere, in any order, with no shared state |
| Stop criteria (R6) | Written thresholds — convergence is decided by numbers, not by feel |

## Workflow (7 phases)

1. **Intent anchoring** — no generation before the test intent is written down
2. **Input modeling** — boundaries, equivalence classes, contracts
3. **Oracle design** — expected outcomes first
4. **Dual-track case generation** — intent cases (hand-readable) + mechanical cases (property/pairwise)
5. **Isolation & repeatability**
6. **Execute → feedback → converge** against mutation score
7. **Adjudication & delivery** with a self-check list

## Why it fits this repo

The engineering domain's AGENTS.md demands decidable gates; this skill answers "what does a *sufficient* test look like" with a measurable bar (mutation score + written stop criteria), and ships a failure-mode diagnosis table so new projects don't rediscover the same traps.

## Read the source

- [SKILL.md (Chinese)](../../../src/engineering/skills/unit-test-designer/SKILL.md) — full theory→rules mapping, output schema, stop criteria, failure-mode library
