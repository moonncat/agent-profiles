<div class="hero" markdown="0">
  <canvas id="particles" aria-hidden="true"></canvas>
  <div class="hero-inner">
    <div class="hero-badge">Open-source · Theory-driven · Platform-agnostic</div>
    <h1 class="hero-title">Professional AI agents,<br>built on <span class="grad">domain theory</span></h1>
    <p class="hero-sub">Not another "you are an expert" persona. Every rule here is <strong>decidable</strong>, every workflow is <strong>executable</strong>, every verdict needs <strong>evidence</strong>.</p>
    <div class="typewriter" id="typewriter" aria-live="polite"></div>
    <div class="hero-cta">
      <a class="btn btn-primary" href="engineering/">Engineering domain</a>
      <a class="btn btn-ghost" href="power-platform/">Power Platform migration</a>
    </div>
  </div>
</div>

<section class="band band-value" id="value" markdown="0">
  <h2 class="band-title">Business Value <span class="zh">· 业务价值</span></h2>
  <p class="band-sub">Anonymized case study — one enterprise approval system (47 flows / 834 actions) fully migrated in ~2.5 months.</p>
  <div class="stat-grid">
    <div class="stat-card reveal"><div class="stat-num" data-count="83" data-prefix="−" data-suffix="%">−0%</div><div class="stat-label">flows replaced by 8 services<br><span class="zh">47 条流收敛为 8 个服务</span></div></div>
    <div class="stat-card reveal"><div class="stat-num" data-count="94" data-prefix="−" data-suffix="%">−0%</div><div class="stat-label">discrete actions folded into ~50 beans<br><span class="zh">834 个动作收敛为约 50 个组件</span></div></div>
    <div class="stat-card reveal"><div class="stat-num" data-count="99" data-prefix="−" data-suffix="%">−0%</div><div class="stat-label">time to add an approval role<br><span class="zh">新增审批角色 2–3 天 → 5 分钟</span></div></div>
    <div class="stat-card reveal"><div class="stat-num" data-count="100" data-suffix="%">0%</div><div class="stat-label">verdicts backed by measurements<br><span class="zh">验收判定 100% 带测量证据</span></div></div>
  </div>
</section>

<section class="band band-pipeline" id="pipeline" markdown="0">
  <h2 class="band-title">How it works <span class="zh">· 六阶段工厂</span></h2>
  <p class="band-sub">A gated factory loop — each stage produces a durable asset, no stage may skip its gate.</p>
  <svg class="pipeline" viewBox="0 0 960 190" role="img" aria-label="Six-stage migration factory pipeline">
    <defs>
      <linearGradient id="flow" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#7c4dff"/><stop offset="1" stop-color="#00e5ff"/>
      </linearGradient>
    </defs>
    <path id="pipe" d="M 60 70 H 900" stroke="url(#flow)" stroke-width="3" fill="none" stroke-dasharray="10 8"/>
    <path d="M 900 70 V 130 H 60 V 70" stroke="#7c4dff" stroke-width="2" fill="none" opacity=".45" stroke-dasharray="6 6"/>
    <text x="480" y="158" class="pipe-loop-label">closed loop · 感知 → 比较 → 决策 → 执行 → 再感知</text>
    <g class="pipe-node">
      <circle cx="60"  cy="70" r="22" class="node-dot"/><text x="60"  y="75" class="node-num">0</text><text x="60"  y="112" class="node-label">Identity</text>
      <circle cx="228" cy="70" r="22" class="node-dot"/><text x="228" y="75" class="node-num">1</text><text x="228" y="112" class="node-label">Baseline</text>
      <circle cx="396" cy="70" r="22" class="node-dot"/><text x="396" y="75" class="node-num">2</text><text x="396" y="112" class="node-label">Classify</text>
      <circle cx="564" cy="70" r="22" class="node-dot"/><text x="564" y="75" class="node-num">3</text><text x="564" y="112" class="node-label">Skeleton</text>
      <circle cx="732" cy="70" r="22" class="node-dot"/><text x="732" y="75" class="node-num">4</text><text x="732" y="112" class="node-label">Implement</text>
      <circle cx="900" cy="70" r="22" class="node-dot"/><text x="900" y="75" class="node-num">5</text><text x="900" y="112" class="node-label">Baseline QA</text>
    </g>
    <circle r="6" fill="#00e5ff">
      <animateMotion dur="7s" repeatCount="indefinite"><mpath href="#pipe"/></animateMotion>
    </circle>
  </svg>
  <div class="gate-row reveal">
    <div class="gate-chip">contract review</div><div class="gate-chip">classification review</div>
    <div class="gate-chip">compile + unit green</div><div class="gate-chip">PR gates</div><div class="gate-chip">delivery verdict</div>
  </div>
</section>

<section class="band band-scale" id="scale" markdown="0">
  <h2 class="band-title">Scalability <span class="zh">· 规模化</span></h2>
  <p class="band-sub">The engine is built <strong>once</strong>; every new solution re-binds data and runs the same quality machine.</p>
  <div class="scale-grid">
    <div class="scale-col reveal">
      <h3>Fixed once <span class="zh">· 一次建设</span></h3>
      <ul class="tick-list">
        <li>Decision tree (28 crossroads)</li>
        <li>Codegen templates + conventions</li>
        <li>QA harness machinery</li>
        <li>Gate pipeline + evidence rules</li>
      </ul>
    </div>
    <div class="scale-col reveal">
      <h3>Per solution <span class="zh">· 逐项目绑定</span></h3>
      <ul class="tick-list">
        <li>Baseline contracts + golden samples</li>
        <li>Personas &amp; reference data</li>
        <li>Lane-scoped tickets</li>
        <li>Re-scoring &amp; rulings</li>
      </ul>
    </div>
  </div>
  <div class="lanes" id="lanes">
    <div class="lane reveal"><span class="lane-id">Lane 1</span><span class="lane-bar"></span></div>
    <div class="lane reveal"><span class="lane-id">Lane 2</span><span class="lane-bar"></span></div>
    <div class="lane reveal"><span class="lane-id">Lane 3</span><span class="lane-bar"></span></div>
    <div class="lane reveal"><span class="lane-id">Lane N</span><span class="lane-bar lane-bar-n"></span></div>
  </div>
  <p class="lanes-cap">Multi-lane parallel migration — each lane owns its tickets and knowledge, all lanes share one gate pipeline.</p>
</section>

<section class="band band-domains" id="domains" markdown="0">
  <h2 class="band-title">Four domains <span class="zh">· 四个领域</span></h2>
  <div class="domain-grid">
    <a class="domain-card reveal" href="engineering/">
      <div class="domain-icon">⚙️</div>
      <h3>Engineering</h3>
      <p>Engineering-control agent: entropy pre-flight, MAPE-K closed loops, sensor discipline, hard gates. Skills for unit-test design, issue-driven delivery pipelines, scheduler hardening, executor guardrails, orchestration, and second-order pipeline review.</p>
      <span class="domain-link">Explore →</span>
    </a>
    <a class="domain-card reveal" href="power-platform/">
      <div class="domain-icon">🔁</div>
      <h3>Power Platform Migration</h3>
      <p>Migration engineering agent: baseline-as-single-truth, six-stage factory, evidence-based acceptance, decision tree D1–D28, agent execution loops.</p>
      <span class="domain-link">Explore →</span>
    </a>
    <a class="domain-card reveal" href="banking/">
      <div class="domain-icon">🏦</div>
      <h3>Banking</h3>
      <p>Business analyst agent: map the business, decompose requirements to build-ready granularity, and answer implementation questions with evidence — so the team never has to guess.</p>
      <span class="domain-link">Explore →</span>
    </a>
    <a class="domain-card reveal" href="quality-assurance/">
      <div class="domain-icon">🧪</div>
      <h3>Quality Assurance</h3>
      <p>QA acceptance agent: Verification & Validation with evidence — both "passed" and "failed" carry proof, criteria, and a traceable chain.</p>
      <span class="domain-link">Explore →</span>
    </a>
  </div>
</section>

<section class="band band-trust" id="trust" markdown="0">
  <h2 class="band-title">Trust by construction <span class="zh">· 可信来自机制</span></h2>
  <div class="trust-grid">
    <div class="trust-item reveal"><span class="tick">✓</span><div><strong>Evidence or it didn't happen</strong> — a verdict without <code>file:line</code> or an executed case is not a verdict.</div></div>
    <div class="trust-item reveal"><span class="tick">✓</span><div><strong>Gates are read-only to executors</strong> — lowering thresholds or skipping tests is a forbidden move (Goodhart).</div></div>
    <div class="trust-item reveal"><span class="tick">✓</span><div><strong>Drift register, not vibes</strong> — every difference between implementation and baseline is logged and disposed in three ways.</div></div>
    <div class="trust-item reveal"><span class="tick">✓</span><div><strong>Human override everywhere</strong> — 3-round convergence caps, fail-safe defaults, ruling records.</div></div>
  </div>
</section>

<section class="band band-start" id="start" markdown="0">
  <h2 class="band-title">Quick start</h2>
  <div class="start-grid">
    <div class="start-step reveal"><span class="step-num">1</span><div>Clone and pick a domain<pre><code>git clone https://github.com/moonncat/agent-profiles.git ~/agent-profiles</code></pre></div></div>
    <div class="start-step reveal"><span class="step-num">2</span><div>Install the agent (add frontmatter at the top)<pre><code>cp ~/agent-profiles/power-platform/AGENTS.md .opencode/agents/migration.md</code></pre></div></div>
    <div class="start-step reveal"><span class="step-num">3</span><div>Install skills<pre><code>cp -r ~/agent-profiles/power-platform/skills/* .opencode/skills/</code></pre></div></div>
  </div>
  <p class="start-note">Works with opencode, Claude Code, and any tool that loads markdown agents &amp; skills.</p>
</section>
