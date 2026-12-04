// auditable-testing 步骤证据助手（模板）—— 对齐 SKILL.md §3 Phase 2 / §4 判定规则。
// 职责：每步自动落盘三元组 = test_data + 断言结果 + 全页截图，并在用例结束时写出案片段 JSON。
// 立场（R-02）：截图是证据，断言才是预言；本助手不产生判定，判定由 generate-report.mjs 机械执行（R-10）。

import { test, expect, type Page } from '@playwright/test';
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

export interface StepAssertion {
  name: string;
  result: 'pass' | 'fail';
  error?: string;
}

export interface StepRecord {
  step_id: number;
  action: string;
  test_data: Record<string, unknown>;
  expected: string;
  actual?: string;
  assertions: StepAssertion[];
  screenshot: string | null; // 相对 evidence/<run>/ 的路径；null = 缺失（报告判 BLOCKED）
  oracle?: string;
  confidence?: number;
}

export interface CaseMeta {
  case_id: string;
  ac_ref: string;
  title: string;
  method: string;
  business_consequence: string; // 必填（R-04）——空字符串在报告中判 BLOCKED
}

const stepLog: StepRecord[] = [];
const runId = process.env.RUN_ID ?? `run-${new Date().toISOString().replace(/[:.]/g, '-')}`;
const evidenceRoot = () => process.env.EVIDENCE_DIR ?? 'evidence';
let caseMeta: CaseMeta | null = null;

/** 用例开始时调用：登记案元信息并清空步骤日志。 */
export function beginCase(meta: CaseMeta): void {
  caseMeta = meta;
  stepLog.length = 0;
}

/**
 * 步骤级证据包装器。
 * - fn 内的 expect() 失败会被记录为 fail 断言并向上抛出（步骤即失败）；
 * - 断言全过后自动拍全页截图并挂载 test_data；
 * - name 必须与用例规格 yaml 的步骤同序同名（1:1，R-01）。
 */
export async function step(
  page: Page,
  name: string,
  data: StepRecord['test_data'],
  expected: string,
  fn: (assert: (name: string, fn: () => Promise<void>) => Promise<void>) => Promise<void>,
): Promise<void> {
  const stepId = stepLog.length + 1;
  const assertions: StepAssertion[] = [];

  await test.step(name, async () => {
    const assert = async (assertName: string, assertFn: () => Promise<void>) => {
      try {
        await assertFn();
        assertions.push({ name: assertName, result: 'pass' });
      } catch (e) {
        assertions.push({ name: assertName, result: 'fail', error: String(e) });
        throw e; // 断言失败即步骤失败；截图仍会被落盘（失败现场也是证据）
      }
    };

    let shotRel: string | null = null;
    try {
      await fn(assert);
    } finally {
      // 无论成败都取证：失败现场截图比成功截图更有审计价值
      const caseId = caseMeta?.case_id ?? 'unknown';
      const shotDir = join(evidenceRoot(), runId, caseId);
      mkdirSync(shotDir, { recursive: true });
      const fileName = `step-${String(stepId).padStart(2, '0')}.png`;
      await page.screenshot({ path: join(shotDir, fileName), fullPage: true });
      shotRel = `${caseId}/${fileName}`; // evidence-root 相对路径（报告生成器约定）
      await test.info().attach(`${fileName}-data`, {
        body: JSON.stringify(data, null, 2),
        contentType: 'application/json',
      });
      await test.info().attach(fileName, { path: join(shotDir, fileName), contentType: 'image/png' });
    }

    stepLog.push({ step_id: stepId, action: name, test_data: data, expected, assertions, screenshot: shotRel });
  });
}

/** human_judgement 步骤必须调用（R-02）：置信度 + 人工复核建议进入证据链。 */
export function noteHumanJudgement(stepId: number, confidence: number, reviewHint: string): void {
  const rec = stepLog.find((s) => s.step_id === stepId);
  if (rec) {
    rec.oracle = 'human_judgement';
    rec.confidence = confidence;
  }
  test.info().annotations.push({ type: 'human_judgement', description: `step ${stepId}: ${reviewHint} (confidence=${confidence})` });
}

/**
 * 用例结束时调用（afterEach 或 try/finally）：写出案片段 JSON 供 generate-report.mjs 消费。
 * 片段不含 verdict —— 判定属于报告生成器，禁止在测试侧自评（R-10）。
 */
export function flushCase(meta: CaseMeta, actualSummary?: string): void {
  const runDir = join(evidenceRoot(), runId);
  mkdirSync(join(runDir, meta.case_id), { recursive: true });
  if (!existsSync(join(runDir, 'run.json'))) {
    // 页眉字段（R-09）：run_id + commit 必须存在，报告生成器缺失即告警
    writeFileSync(join(runDir, 'run.json'), JSON.stringify({
      run: { run_id: runId, commit: process.env.GIT_COMMIT ?? 'unknown', started_at: new Date().toISOString(), environment: {} },
    }, null, 2));
  }
  const fragment = { ...meta, steps: stepLog };
  writeFileSync(join(runDir, `${meta.case_id}.json`), JSON.stringify(fragment, null, 2));
}
