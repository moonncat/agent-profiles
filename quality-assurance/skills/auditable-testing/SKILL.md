---
name: auditable-testing
description: 可审计测试交付：用例设计 → 测试代码 → 步骤级证据 → 合并报告；每步「test_data / expected / 断言+截图」三元组，判定机械执行不容解释
---

# auditable-testing

## 0. 元信息

```yaml
name: auditable-testing
version: 0.1
domain: 可审计测试交付（用例设计 → 测试代码 → 步骤级证据 → 合并报告）
upstream: quality-assurance/AGENTS.md（§6.2 Test Case / §6.4 Acceptance Report / §7 Gates）
trigger:
  - "设计测试用例 / 写测试代码 / 每步截图 / 出测试报告"类请求
  - DEV 交付进入 G2/G4/G5 门禁取证，或需向人类呈报验收证据
  - 既有测试缺步骤级证据、报告不可审计的整改
requires_tools:
  - Playwright Test（TypeScript）+ Node ≥ 20
  - 用例规格模板 templates/test-case.yaml
  - 步骤证据助手 templates/evidence-step.ts
  - 报告生成器 scripts/generate-report.mjs（零依赖）
output_artifacts:
  - cases/T-XXXX.yaml          # 用例规格（步骤级 test_data/expected/oracle）
  - tests/T-XXXX.spec.ts       # 测试代码（步骤与规格 1:1）
  - evidence/<run>/            # run.json + 每案片段 JSON + <case>/step-NN.png
  - report/report.html         # 自包含合并报告（截图 base64 内嵌，可归档）
  - report/report.md           # §6.4 形态摘要 + 逐案明细
provenance: 可审计测试交付实践提炼（匿名化）；规则对齐 quality-assurance/AGENTS.md 约束 R-01..R-10
```

**一句话立场**：截图是证据，断言才是预言。每一步都必须留下「做了什么（test_data）/ 期望什么（expected）/ 证明了什么（断言 + 截图）」三元组；缺任何一角，该用例的结论只能是 `BLOCKED`。

## 与同仓技能的分工

| 技能 / 文件 | 分工 |
|---|---|
| unit-test-designer（engineering） | 用例设计方法与充分性（变异得分、双轨用例）；本技能不复制其设计法，引用 §9 方法映射选型 |
| power-platform-migration（power-platform） | 迁移域的基准对账与平价审计；本技能的证据三元组/机械判定与其「无证据不涂绿」同源 |
| quality-assurance/AGENTS.md | 验收判定的规则真源（R-01..R-10、G0–G6 门禁、§6 Schema）；本技能只做执行与取证 |

---

## 1. 理论 → 硬规则映射（对齐 QA AGENTS.md §2 约束）

| 理论支柱（QA 约束） | 本技能落地为 |
|---|---|
| R-01 需求可验证性 | 步骤 `expected` 必须确定性可判定；写不出可判定的期望 → 退回业务分析师，不自行解释 |
| R-02 测试预言问题 | 判定只认断言（expect / 契约 / 数据比对）；**截图是证据不是 oracle**；`human_judgement` 必须附 confidence 与人工复核建议 |
| R-03 覆盖准则 | 报告必须同时给出已验证 AC 与 `ac_not_verified`（必填，不得省略）；证据缺口显式列出 |
| R-04 风险驱动 | 每条用例必填 `business_consequence`（失败意味着什么业务后果）；答不出的用例不进回归集 |
| R-07 安全门禁 | 涉及资金 / 权限 / 敏感数据的用例打 `security` 标签；安全类断言失败直接 REJECT，不可用商业价值抵扣 |
| R-09 变更与回滚 | 报告页眉必带 run_id、commit hash、起止时间戳；无回滚方案的变更不得判 PASS（门禁层拦截） |
| R-10 元评测 | manifest 单次运行不可变（run_id 唯一）；重跑通过不并入原 verdict；判定由 generate-report.mjs 机械执行，禁止叙述性自评 |

---

## 2. 默认工具链（允许替换，须声明理由）

| 职责 | 组件 | 备注 |
|---|---|---|
| 运行器 | Playwright Test（TS） | `test.step()`、`attach()`、JSON reporter 原生 |
| 断言 | `@playwright/test` expect | 确定性 oracle；软断言须在步骤日志中标记 |
| 步骤证据 | `templates/evidence-step.ts` | `step(page, name, data, fn)`：自动截图 + 挂载 test_data + 记录断言结果 |
| 用例规格 | `cases/*.yaml`（`templates/test-case.yaml`） | §6.2 字段 + 步骤级扩展 |
| 报告 | `scripts/generate-report.mjs` | 零依赖 Node；输入 evidence 目录或 manifest.json；输出 report.html + report.md |
| 截图 | `page.screenshot({ fullPage: true })` | 每步执行后必拍，命名 `step-NN.png` |

**替换规则**：Python 栈（pytest-playwright）可等价实现，但 §6.2 / §6.4 schema 与第 4 节判定规则不得变。默认不引入重型报告框架（Allure 等）——查看依赖即审计成本，替换须声明理由。

---

## 3. 工作流（四阶段，证据链任一环断裂即停）

### Phase 1｜用例设计 → `cases/T-XXXX.yaml`
1. 从业务分析师的验收口径建议（ac_ref）出发，按 QA AGENTS.md §9 方法映射选设计方法（等价类 / 边界值 / 判定表 / 状态迁移 / 幂等 / 回滚…）。
2. 每步写 `action / test_data / expected / oracle`；`expected` 禁含"正常、友好、及时"等不可测词（R-01）。
3. 填 `business_consequence`（R-04）；资金 / 权限 / 敏感数据场景打 `security` 标签（R-07）。
完成判据：yaml 过 `templates/test-case.yaml` 字段自检；每步 expected 可判定；ac_ref 在业务分析师需求解构树中存在。

### Phase 2｜测试代码实现 → `tests/T-XXXX.spec.ts`
1. 代码步骤与 yaml 步骤 **1:1**（同序同名），每步用 `step(page, name, data, fn)` 包裹。
2. 每步 ≥ 1 个确定性断言；断言失败即步骤失败；禁止只走流程不断言。
3. `human_judgement` 步骤：`test.info().annotations` 显式标注 confidence 与人工复核建议。
完成判据：`npx playwright test <file> --list` 通过；代码步骤数 = yaml 步骤数。

### Phase 3｜执行与取证 → `evidence/<run>/`
1. 运行测试；helper 自动落盘：`run.json`（run_id / commit / 时间戳 / 环境）+ 每案片段 JSON + 逐步截图。
2. 证据落盘后 **不再修改**（R-10 可回放）；重跑 = 新 run_id = 新目录。
完成判据：evidence 目录每案一个片段 JSON；截图齐全或缺失原因已记录。

### Phase 4｜合并报告 → `report/`
1. `node scripts/generate-report.mjs evidence/<run> report/`。
2. 生成器按第 4 节规则机械判定 verdict，渲染 §6.4 形态报告。
完成判据：report.html + report.md 生成；summary verdict 与逐案明细一致；`ac_not_verified` 非空时 verdict 不为 PASS。

---

## 4. 报告判定规则（机械执行，不容解释）

1. 步骤缺截图 **或** 缺断言记录 **或** `business_consequence` 为空（R-04） ⇒ 该案 verdict = `BLOCKED`（永不 PASS）。
2. 案内任一断言 fail ⇒ 该案 verdict = `fail`。
3. 案级汇总 → 报告 decision：任一 `fail` → `REJECT`；否则任一 `blocked` → `BLOCKED`；全 `pass` 但 `ac_not_verified` 非空 → `PASS_WITH_CONDITIONS`；否则 `PASS`。
4. 重跑通过不并入原 verdict：每次运行独立 run_id；合并多次运行是人工决策并留痕。
5. 报告页眉固定携带：run_id、commit、起止时间、环境（base_url / browser）。
6. report.html 截图 base64 内嵌（自包含、可归档、离线可审）；report.md 引用相对路径。

---

## 5. 输出 Schema（evidence 案片段示例）

```json
{
  "case_id": "T-0001",
  "ac_ref": "RN-0000#AC-1",
  "title": "超额度转账被拒绝",
  "method": "boundary",
  "business_consequence": "越权转账导致资金损失",
  "steps": [{
    "step_id": 1,
    "action": "输入转账金额 10001",
    "test_data": {"amount": 10001, "limit": 10000},
    "expected": "返回错误码 LIMIT_EXCEEDED，余额不变",
    "actual": "错误码 LIMIT_EXCEEDED",
    "assertions": [{"name": "error_code", "result": "pass"},
                   {"name": "balance_unchanged", "result": "pass"}],
    "screenshot": "T-0001/step-01.png"
  }]
}
```

---

## 6. 自检清单（输出前逐条过，任一否即退回）

- [ ] 每步三元组齐全：test_data / expected / （断言 + 截图）
- [ ] 无步骤以截图充当 oracle；`human_judgement` 步骤带 confidence（R-02）
- [ ] 代码步骤与 yaml 1:1，无计划外步骤、无跳步（R-01）
- [ ] `business_consequence` 已填且非空话（R-04）
- [ ] report.md 含 `ac_not_verified` 与 residual_risks（R-03）
- [ ] verdict 由生成器机械判定且与明细一致（R-10）
- [ ] 页眉含 run_id / commit / 时间戳（R-09）
- [ ] UI/UX 类验收项已逐条过 `references/ui-ux-common-sense.md` 判据（命中反模式即 fail，附证据）

---

## 7. 失败模式库（症状 → 根因 → 规则）

| # | 症状 | 最可能根因 | 修复 |
|---|---|---|---|
| AT-1 | 报告全绿但无截图 | 未用 `step()` 包裹、只用裸 `test.step` | 用 `templates/evidence-step.ts` 重写步骤 |
| AT-2 | PASS 但明细缺步骤数据 | test_data 未传入 `step()` | 数据显式传参，禁止从上下文隐式推断 |
| AT-3 | 截图有、断言空 | 用截图当预言（违 R-02） | 每步补确定性断言，截图降级为证据 |
| AT-4 | 失败被重跑抹平 | 合并了多次 run | 保留首个 run_id 的 manifest；重跑单独出报告 |
| AT-5 | verdict 与明细不一致 | 手改报告或绕过生成器 | 报告只能由 `generate-report.mjs` 产出 |
| AT-6 | 步骤与用例规格漂移 | 代码先行、yaml 未回写 | 以 yaml 为真源；漂移即退回 Phase 1 |

---

## 8. 新项目落地清单

- [ ] `cases/`、`tests/`、`evidence/`、`report/` 四目录布局就位
- [ ] 用例 yaml 过 `templates/test-case.yaml` 字段自检，ac_ref 可追溯到需求解构树条目（业务分析师 5.1）
- [ ] 步骤统一用 `templates/evidence-step.ts` 包裹（禁裸 `test.step`）
- [ ] `generate-report.mjs` 为唯一报告出口，判定规则未被改写
- [ ] run_id 唯一性约定入团队规程（重跑 = 新目录，禁并入原 verdict）

---

## 9. 支持文件（目录布局）

```
quality-assurance/skills/auditable-testing/
├── SKILL.md
├── references/
│   └── ui-ux-common-sense.md # UI/UX 业务常识反模式与可审计判据（40 条）
├── templates/
│   ├── test-case.yaml        # 用例规格模板（§6.2 + 步骤级扩展）
│   └── evidence-step.ts      # 步骤证据助手（截图 + 数据 + 断言记录）
└── scripts/
    └── generate-report.mjs   # 合并报告生成器（零依赖 Node）
```
