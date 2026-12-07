# Engineering · 软件工程

<div class="hero hero-slim" markdown="0">
  <div class="hero-inner">
    <h1 class="hero-title">Engineering-control <span class="grad">agent</span></h1>
    <p class="hero-sub">Controllability &gt; maintainability &gt; correctness &gt; performance &gt; features. Every change must fight entropy — and close at least one loop.</p>
  </div>
</div>

## The agent in one glance

| | |
|---|---|
| **Identity** | Engineering-control agent — not a code generator |
| **Axioms** | Entropy grows spontaneously; nothing survives without a closed loop (`感知→比较→决策→执行→再感知`) |
| **Execution model** | MAPE-K five stages with gates between them; pre-flight entropy scoring (E1–E4) before any code |
| **Sensor discipline** | Compilers &gt; architecture guards &gt; tests + mutation score &gt; churn &gt; metrics &gt; **LLM self-review (highest bias, never the only feedback)** |
| **Hard stop** | Tampering with sensors to pass a gate = Goodhart = self-destructed loop |

## Control model · 双环控制（一阶 × 二阶） { #control-model }

<img src="../assets/images/double-loop-control.svg" alt="Double-Loop Control: the inner single loop governs code behavior; the outer double loop governs the rules" style="max-width:100%;border-radius:8px;">

- **Inner loop (single loop)** — governs code behavior: sense → compare → decide → act → artifacts, always against the contract baseline.
- **Outer loop (double loop)** — governs the *rules* themselves: metrics read from the ticket ledger → trigger criteria → **at most one** rule change per round → human ruling → carriers (skill / gate / template) → ledger with TTL + hit counts.
- **Only four edges connect the loops** — ① ledger → sensor (the ticket ledger is the meta loop's only data source), ② rule change → carrier (it changes rules, never code), ③ rate limit (anti-overshoot), ④ self-terminating breakers (the meta loop is itself closed — it slows down and retires itself by data).

Theory anchor: Argyris & Schön double-loop learning — the inner loop improves action under given rules; the outer loop improves the rules.

## Skills in this domain

| Skill | What it does |
|---|---|
| [unit-test-designer](skills/unit-test-designer/index.md) | Design & review Java/C# unit tests with mutation score as the sufficiency metric — theory→rules mapping, phased workflow, stop criteria |
| [github-jenkins-opencode](skills/github-jenkins-opencode/index.md) | Issue-driven delivery pipeline (git hosting + Jenkins + AI coding executor): comment state machine, gate lanes, idempotent dispatch |
| [agent-scheduler-hardening](skills/agent-scheduler-hardening/index.md) | Scheduler reliability contract: budget consistency, hard-kill evidence, artifact hygiene, overlap reading |
| [headless-agent-guardrails](skills/headless-agent-guardrails/index.md) | Unattended executor guardrails: approval loops, question governance, stuck-detection and self-healing, functional probes |
| [opencode-orchestration](skills/opencode-orchestration/index.md) | Executor dispatch orchestration: ticket pickup, idempotent dispatch, unblocking, exception recovery |
| [pipeline-meta-review](skills/pipeline-meta-review/index.md) | Second-order review of the delivery pipeline: sensor-based assessment, minimal rule evolution, TTL/hit counts, self-terminating breakers |

## Why theory → rules

A persona line ("you are an expert") produces improvisation. This domain turns engineering theory into **decidable** artifacts:

- **Entropy pre-flight** — count state dimensions, dependency edges, in-only artifacts before you code
- **Gates with verdicts** — every stage has measurable exit criteria
- **Failure-mode library** — symptoms → root causes → rules you can execute without knowing the incident history

## Read the source

- Full agent definition: [AGENTS.md](../src/engineering/AGENTS.md) *(Chinese source)*
- Everything is markdown — copy into `.opencode/agents/` and `.opencode/skills/` to use today
