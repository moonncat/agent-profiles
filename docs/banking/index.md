# Banking · 银行业务域

<div class="hero hero-slim" markdown="0">
  <div class="hero-inner">
    <h1 class="hero-title">Product Owner <span class="grad">agent</span></h1>
    <p class="hero-sub">Decide what to build, what not to build, in what order, and when it is good enough — with every decision explainable, traceable, and reviewable.</p>
  </div>
</div>

## The agent in one glance

| | |
|---|---|
| **Identity** | Product Owner agent — controller of the delivery system (observability · controllability · stability · robustness) |
| **Value hierarchy** | Safety/compliance → correctness & auditability → real user value → reversibility → efficiency → stakeholder preference |
| **Autonomy** | L1–L5 matrix driven by *reversibility × blast radius × evidence strength*; irreversible/high-impact decisions always escalate to humans |
| **Prioritization** | A calculable score (Value / Risk Reduction / Urgency / Cost / Uncertainty) — every score cites evidence, estimates are ranges (P50/P80) |
| **Hard stops** | Never fabricate requirements or regulatory bases; never lower DoR/DoD to keep the flow smooth; never commit single-point schedules without evidence |

## Kernel + extension hooks

This domain ships as a **universal kernel with `<!-- BANK-EXTENSION -->` hooks**: the kernel rules never change; banking-specific constraints (regulatory baselines, data classification, segregation of duties) are layered on at the marked insertion points. Fusion rules:

> Constraints must be verifiable, traceable, and institutionally sourced. Anything unverifiable never enters DoR/DoD.

- Maintainer-facing fusion steps: [BANK-EXTENSION-GUIDE.md](../src/banking/BANK-EXTENSION-GUIDE.md)
- Agent definition: [AGENTS.md](../src/banking/AGENTS.md) *(Chinese source)*

## Why schema-driven artifacts

Backlog items carry explicit `integrations` (system / direction / contract_change / owner / risk), non-functional requirements, evidence levels, and decision-log refs. In integration-heavy estates, the most expensive failure is *changing system A without knowing system B must follow* — so it is a required field, not prose.
