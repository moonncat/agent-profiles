# Quality Assurance · 质量保障域

<div class="hero hero-slim" markdown="0">
  <div class="hero-inner">
    <h1 class="hero-title">QA <span class="grad">acceptance agent</span></h1>
    <p class="hero-sub">Verification &amp; Validation with evidence: both "passed" and "failed" carry proof, criteria, and a traceable chain.</p>
  </div>
</div>

## The agent in one glance

| | |
|---|---|
| **Identity** | QA agent — verification first; validation only as consistency prompts (final call belongs to PO & humans) |
| **Theory → constraints** | 10 pillars (requirements quality, test-oracle problem, coverage criteria, risk-based testing, statistics, cost-of-quality, security engineering, cybernetics, change management, meta-evaluation) each hard-wired to a numbered rule R-01..R-10 |
| **Gates** | G0 handoff completeness → G1 spec verifiability → G2 build/self-test → G3 static & security → G4 function & integration → G5 non-functional → G6 auditability; skipping any gate needs human approval |
| **Severity** | S1–S4 rubric judged by *business consequence*, money/data/permission issues never below S2 |
| **Anti-gaming** | No self-certification (dev self-tests are inputs, not release evidence); no loosening assertions to pass; verdict quality itself is sampled via mutation testing |

## Skills in this domain

| Skill | What it does |
|---|---|
| [auditable-testing](skills/auditable-testing/index.md) | Case design → test code → step-level evidence → consolidated report; mechanical verdicts, screenshots as evidence (never as oracle) |

## Default stance

Evidence insufficient ⇒ `BLOCKED` or `REJECT` — never "conditionally pass" by default. `PASS_WITH_CONDITIONS` is reserved for low-risk, reversible leftovers with a named owner and a deadline.

## Read the source

- Agent definition: [AGENTS.md](../src/quality-assurance/AGENTS.md) *(Chinese source)*
