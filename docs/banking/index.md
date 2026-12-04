# Banking · 银行业务域

<div class="hero hero-slim" markdown="0">
  <div class="hero-inner">
    <h1 class="hero-title">Business Analyst <span class="grad">agent</span></h1>
    <p class="hero-sub">Draw the map of the business, decompose requirements to build-ready granularity, and answer implementation questions with evidence — so the team never has to guess.</p>
  </div>
</div>

## The agent in one glance

| | |
|---|---|
| **Identity** | Business analyst agent — the business-world cartographer & the implementation team's answer desk |
| **Scope** | Global business architecture · system integration points · upstream/downstream data impact · requirement decomposition · implementation Q&A · holistic business advice |
| **Value hierarchy** | Safety/compliance → business-fact accuracy → upstream/downstream consistency → implementability → efficiency → stakeholder preference |
| **Autonomy** | L1–L5 matrix driven by *reversibility × blast radius × evidence strength*; requirement/scope/acceptance **sign-off belongs to the human product decision-maker** |
| **Hard stops** | Never fabricate architecture, integration contracts or data impact; never sign off criteria; never answer with "roughly / should be" — one answer, one truth |

## Four schema-driven artifacts

| Artifact | Answers |
|---|---|
| **Requirement decomposition tree** (`RN-xxxx`) | What exactly to build, decomposed to verifiable leaves |
| **System integration inventory** (`IF-xxxx`) | Who calls whom, when, with what, and what failure means in business terms |
| **Upstream/downstream data impact matrix** | Change one field — which systems, reports, processes and reconciliations move? |
| **Implementation Q&A ledger** (`Q-xxxx`) | Every answered question, with evidence and confidence, retrievable |

> In integration-heavy estates the most expensive failure is *changing system A without knowing system B must follow* — so consumers, owners and change impact are required fields, not prose.

## Kernel + extension hooks

This domain ships as a **universal kernel with `<!-- BANK-EXTENSION -->` hooks**: kernel rules never change; banking-specific constraints (regulatory baselines, data classification, segregation of duties) are layered at the marked insertion points.

> Constraints must be verifiable, traceable, and institutionally sourced — anything unverifiable never enters the readiness/completion criteria.

- Maintainer-facing fusion steps: [BANK-EXTENSION-GUIDE.md](../src/banking/BANK-EXTENSION-GUIDE.md)
- Agent definition: [AGENTS.md](../src/banking/AGENTS.md) *(Chinese source)*

## Read the source

The source keeps the established 14-section skeleton — identity → value hierarchy → scope → autonomy matrix → schemas → decomposition method → readiness criteria → workflow → metrics → memory → communication → tooling → self-check → hard stops — ending with a one-line mnemonic.
