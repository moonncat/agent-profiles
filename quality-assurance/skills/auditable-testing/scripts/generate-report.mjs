#!/usr/bin/env node
// auditable-testing 合并报告生成器（零依赖）—— SKILL.md §4 判定规则的唯一执行体（R-10）。
// 用法: node generate-report.mjs <evidence-dir | manifest.json> <out-dir>
// 输入: evidence 目录（run.json + 案片段 T-*.json + 截图）或已合并的 manifest.json {run, acceptance, cases}
// 输出: <out-dir>/report.md（§6.4 形态）+ <out-dir>/report.html（自包含，截图 base64 内嵌）
// 判定规则（机械执行，不容解释）:
//   R1 步骤缺截图或缺断言、business_consequence 为空 ⇒ 案 = BLOCKED（永不 PASS）
//   R2 案内任一断言 fail ⇒ 案 = fail
//   R3 decision: 任一 fail → REJECT；否则任一 blocked → BLOCKED；
//      全 pass 但 ac_not_verified 非空 → PASS_WITH_CONDITIONS；否则 PASS
//   R4 判定由本脚本重算，无视片段自带 verdict；重跑 = 新 run_id = 新报告

import { readFileSync, writeFileSync, readdirSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';

// ---------- 载入 ----------

function loadInput(inputPath) {
  const abs = resolve(inputPath);
  if (statSync(abs).isFile()) {
    const m = JSON.parse(readFileSync(abs, 'utf8'));
    return { run: m.run ?? {}, acceptance: m.acceptance ?? {}, cases: m.cases ?? [], root: dirname(abs) };
  }
  const files = readdirSync(abs).filter((f) => f.endsWith('.json')).sort();
  const runFile = files.find((f) => f === 'run.json');
  const run = runFile ? JSON.parse(readFileSync(join(abs, runFile), 'utf8')) : {};
  const cases = files
    .filter((f) => f !== 'run.json')
    .map((f) => JSON.parse(readFileSync(join(abs, f), 'utf8')));
  return { run: run.run ?? run, acceptance: run.acceptance ?? {}, cases, root: abs };
}

function resolveScreenshot(root, fragPath, caseId, shot) {
  if (!shot) return null;
  const candidates = [
    resolve(root, shot),                       // 文档形态：evidence-root 相对路径 "<case>/step-NN.png"
    resolve(dirname(fragPath), shot),          // 片段同目录
    resolve(root, caseId, shot.replace(/^[^/]+\//, '')), // 案目录 + 裸文件名
  ];
  return candidates.find((p) => existsSync(p)) ?? null;
}

// ---------- 判定（§4 R1/R2/R3） ----------

function judgeCase(c) {
  const issues = [];
  if (!c.business_consequence || !String(c.business_consequence).trim()) {
    issues.push('business_consequence 为空（R-04）');
  }
  let hasFail = false;
  for (const s of c.steps ?? []) {
    if (!s.screenshot_path) issues.push(`step ${s.step_id}: 截图缺失（证据不完整）`);
    if (!Array.isArray(s.assertions) || s.assertions.length === 0) issues.push(`step ${s.step_id}: 无断言记录（无 oracle）`);
    if ((s.assertions ?? []).some((a) => a.result === 'fail')) hasFail = true;
  }
  let verdict;
  if (issues.length > 0) verdict = 'blocked';
  else if (hasFail) verdict = 'fail';
  else verdict = 'pass';
  return { verdict, issues };
}

function decide(caseVerdicts, acceptance) {
  if (caseVerdicts.includes('fail')) return 'REJECT';
  if (caseVerdicts.includes('blocked')) return 'BLOCKED';
  if ((acceptance.ac_not_verified ?? []).length > 0) return 'PASS_WITH_CONDITIONS';
  return 'PASS';
}

// ---------- 渲染 ----------

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const mdCell = (s) => String(s ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');
const j = (s) => JSON.stringify(s ?? {});

function renderMarkdown(rep) {
  const L = [];
  L.push(`# Acceptance Report — ${rep.run.run_id ?? '-'}`);
  L.push('');
  L.push(`- report_id: AR-${rep.run.run_id ?? '-'}`);
  L.push(`- handoff_ref: ${rep.run.handoff_ref ?? '-'}`);
  L.push(`- decision: **${rep.decision}**`);
  L.push(`- run_id: ${rep.run.run_id ?? '-'} | commit: ${rep.run.commit ?? '-'} | window: ${rep.run.started_at ?? '-'} → ${rep.run.finished_at ?? '-'}`);
  L.push(`- environment: ${j(rep.run.environment ?? {})}`);
  L.push('');
  L.push('## Summary');
  L.push(`- cases: total ${rep.cases.length}, pass ${rep.stats.pass}, fail ${rep.stats.fail}, blocked ${rep.stats.blocked}`);
  L.push(`- decision rule hit: ${rep.decisionReason}`);
  if (rep.warnings.length) L.push(`- warnings: ${rep.warnings.join('; ')}`);
  L.push('');
  L.push('## Coverage (§6.4)');
  L.push(`- ac_total: ${rep.acceptance.ac_total ?? '-'}`);
  L.push(`- ac_verified: ${j(rep.acceptance.ac_verified ?? [])}`);
  L.push(`- ac_not_verified: ${j(rep.acceptance.ac_not_verified ?? [])} *(mandatory — never omitted)*`);
  L.push('');
  L.push('## Gates');
  L.push(j(rep.acceptance.gates ?? []));
  L.push('');
  L.push('## Defects');
  L.push(j(rep.acceptance.defects ?? {}));
  L.push('');
  L.push('## Residual risks (§6.4, mandatory)');
  L.push(j(rep.acceptance.residual_risks ?? []));
  L.push('');
  L.push('## Case details');
  for (const c of rep.cases) {
    L.push('');
    L.push(`### ${c.case_id} — ${c.title ?? ''}`);
    L.push(`- ac_ref: ${c.ac_ref ?? '-'} | method: ${c.method ?? '-'} | verdict: **${c.verdict}**`);
    L.push(`- business_consequence: ${c.business_consequence ?? '-'}`);
    if (c.issues.length) L.push(`- issues: ${c.issues.join('; ')}`);
    L.push('');
    L.push('| step | action | test_data | expected | actual | assertions | screenshot |');
    L.push('|---|---|---|---|---|---|---|');
    for (const s of c.steps ?? []) {
      const asserts = (s.assertions ?? []).map((a) => `${a.name}:${a.result}`).join(', ') || '—';
      L.push(`| ${s.step_id} | ${mdCell(s.action)} | ${mdCell(j(s.test_data))} | ${mdCell(s.expected)} | ${mdCell(s.actual)} | ${mdCell(asserts)} | ${s.screenshot_ref ?? 'MISSING'} |`);
    }
  }
  L.push('');
  L.push('---');
  L.push('*Generated by generate-report.mjs — verdicts are machine-computed (R-10); screenshots are evidence, assertions are the oracle (R-02).*');
  return L.join('\n');
}

function renderHtml(rep) {
  const caseHtml = rep.cases.map((c) => {
    const steps = (c.steps ?? []).map((s) => {
      const img = s.screenshot_b64
        ? `<img class="shot" src="data:image/png;base64,${s.screenshot_b64}" alt="step ${s.step_id}"/>`
        : '<span class="missing">MISSING</span>';
      const asserts = (s.assertions ?? []).map((a) => `<span class="assert ${a.result}">${esc(a.name)}:${a.result}</span>`).join(' ') || '<span class="missing">no assertions</span>';
      return `<tr><td>${s.step_id}</td><td>${esc(s.action)}</td><td><code>${esc(j(s.test_data))}</code></td><td>${esc(s.expected)}</td><td>${esc(s.actual)}</td><td>${asserts}</td><td>${img}</td></tr>`;
    }).join('\n');
    const issues = c.issues.length ? `<div class="issues">⚠ ${c.issues.map(esc).join('; ')}</div>` : '';
    return `<section class="case"><h3>${esc(c.case_id)} — ${esc(c.title ?? '')} <span class="verdict ${c.verdict}">${c.verdict}</span></h3>
<div class="meta">ac_ref: ${esc(c.ac_ref ?? '-')} | method: ${esc(c.method ?? '-')} | consequence: ${esc(c.business_consequence ?? '-')}</div>${issues}
<table><thead><tr><th>step</th><th>action</th><th>test_data</th><th>expected</th><th>actual</th><th>assertions</th><th>screenshot</th></tr></thead><tbody>${steps}</tbody></table></section>`;
  }).join('\n');
  return `<!doctype html><html><head><meta charset="utf-8"><title>AR-${esc(rep.run.run_id ?? '')}</title>
<style>
body{font:14px/1.5 system-ui,sans-serif;background:#0f1216;color:#dde3ea;margin:2rem auto;max-width:1100px;padding:0 1rem}
h1{font-size:1.4rem} .badge{padding:.15rem .6rem;border-radius:4px;font-weight:700}
.PASS{background:#123d24;color:#7ee2a8} .PASS_WITH_CONDITIONS{background:#3d3412;color:#f0d278}
.REJECT{background:#3d1212;color:#f07878} .BLOCKED{background:#3d2a12;color:#f0a878}
.verdict{padding:.1rem .5rem;border-radius:4px;font-size:.85rem} .verdict.pass{background:#123d24;color:#7ee2a8}
.verdict.fail{background:#3d1212;color:#f07878} .verdict.blocked{background:#3d2a12;color:#f0a878}
table{border-collapse:collapse;width:100%;margin:.5rem 0} th,td{border:1px solid #2a313a;padding:.4rem .5rem;vertical-align:top;text-align:left}
th{background:#1a2027} code{color:#9fd0ff;font-size:.85rem} .shot{max-width:260px;border:1px solid #2a313a;border-radius:4px}
.missing{color:#f07878;font-weight:700} .issues{background:#2a1a12;color:#f0a878;padding:.4rem .6rem;border-radius:4px;margin:.4rem 0}
.assert.pass{color:#7ee2a8} .assert.fail{color:#f07878} .meta{color:#8b96a3;font-size:.85rem}
</style></head><body>
<h1>Acceptance Report — AR-${esc(rep.run.run_id ?? '')} <span class="badge ${rep.decision}">${rep.decision}</span></h1>
<p>run_id: ${esc(rep.run.run_id ?? '-')} | commit: ${esc(rep.run.commit ?? '-')} | window: ${esc(rep.run.started_at ?? '-')} → ${esc(rep.run.finished_at ?? '-')}<br>
environment: <code>${esc(j(rep.run.environment ?? {}))}</code><br>
cases: total ${rep.cases.length}, pass ${rep.stats.pass}, fail ${rep.stats.fail}, blocked ${rep.stats.blocked} | rule hit: ${esc(rep.decisionReason)}</p>
<p>ac_total: ${esc(rep.acceptance.ac_total ?? '-')} | ac_verified: <code>${esc(j(rep.acceptance.ac_verified ?? []))}</code> | ac_not_verified: <code>${esc(j(rep.acceptance.ac_not_verified ?? []))}</code></p>
${caseHtml}
<hr><p><small>Generated by generate-report.mjs — verdicts are machine-computed (R-10); screenshots are evidence, assertions are the oracle (R-02).</small></p>
</body></html>`;
}

// ---------- 主流程 ----------

const [, , inputPath, outDir] = process.argv;
if (!inputPath || !outDir) {
  console.error('usage: node generate-report.mjs <evidence-dir | manifest.json> <out-dir>');
  process.exit(2);
}

const loaded = loadInput(inputPath);
const warnings = [];
if (!loaded.run.run_id) warnings.push('run.json 缺 run_id');
if (!loaded.run.commit) warnings.push('run.json 缺 commit（R-09 页眉不完整）');

const fragIndex = new Map(loaded.cases.map((c) => [c.case_id, c]));
const cases = loaded.cases.map((c) => {
  const steps = (c.steps ?? []).map((s) => {
    const shotAbs = resolveScreenshot(loaded.root, join(loaded.root, `${c.case_id}.json`), c.case_id, s.screenshot);
    return { ...s, screenshot_path: shotAbs, screenshot_ref: s.screenshot ?? null, screenshot_b64: shotAbs ? readFileSync(shotAbs).toString('base64') : null };
  });
  const { verdict, issues } = judgeCase({ ...c, steps });
  return { ...c, steps, verdict, issues };
});

const verdicts = cases.map((c) => c.verdict);
const decision = decide(verdicts, loaded.acceptance);
const decisionReason =
  decision === 'REJECT' ? 'R3: 存在 fail 案' :
  decision === 'BLOCKED' ? 'R3: 存在 blocked 案（证据不完整）' :
  decision === 'PASS_WITH_CONDITIONS' ? 'R3: ac_not_verified 非空' : 'R3: 全案 pass 且 AC 全验证';

const rep = {
  run: loaded.run,
  acceptance: loaded.acceptance,
  cases,
  decision,
  decisionReason,
  warnings,
  stats: {
    pass: verdicts.filter((v) => v === 'pass').length,
    fail: verdicts.filter((v) => v === 'fail').length,
    blocked: verdicts.filter((v) => v === 'blocked').length,
  },
};

mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'report.md'), renderMarkdown(rep));
writeFileSync(join(outDir, 'report.html'), renderHtml(rep));
console.log(`decision=${decision} (${decisionReason})`);
console.log(`cases: pass=${rep.stats.pass} fail=${rep.stats.fail} blocked=${rep.stats.blocked}`);
console.log(`wrote ${join(outDir, 'report.md')} and ${join(outDir, 'report.html')}`);
