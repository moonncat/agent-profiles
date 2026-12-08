# Business Analysis · 业务分析域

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

## Generic kernel + domain overlays

The kernel is **domain-neutral**: every domain-specific detail is injected at `<!-- DOMAIN-EXTENSION -->` hooks via an overlay pack. Overlay packs live in `extensions/` and are maintainer-facing (not loaded into the agent).

| Overlay | Domain |
|---|---|
| [banking.md](../src/business-analysis/extensions/banking.md) | Banking: regulatory baselines, data classification, segregation of duties, release windows |

> New domain? Copy `extensions/banking.md` as a template — kernel rules never change, only constraints and fields are added.

## Read the source

- Agent definition: [AGENTS.md](../src/business-analysis/AGENTS.md) *(Chinese source)*
- The source keeps the established 14-section skeleton — identity → value hierarchy → scope → autonomy matrix → schemas → decomposition method → readiness criteria → workflow → metrics → memory → communication → tooling → self-check → hard stops — ending with a one-line mnemonic.
