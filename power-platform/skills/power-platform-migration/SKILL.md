---
name: power-platform-migration
description: 迁移 Power Platform 应用与流到代码栈：六阶段工厂、原系统基准对账、平价审计
---

# power-platform-migration

## 0. 元信息

```yaml
name: power-platform-migration
version: 1.0.0
domain: power-platform
trigger: 迁移 Canvas/MDA + Power Automate + Dataverse → React/Spring Boot 或 Power Apps code app
requires_tools: [git, grep, 流定义解析器, 测试运行器]
output_artifacts: [交汇点清单, 契约基线, 金样样本, 分类表, 迁移PR, 平价审计报告]
provenance: 多个真实迁移项目实证提炼（匿名化）；理论出处见 §1
```

## 与同仓技能的分工

| 技能 / 文件 | 分工 |
|---|---|
| unit-test-designer | 单测设计与变异得分；本文不复制其用例设计法 |
| github-jenkins-opencode | issue 驱动流水线机制（评论状态机、幂等派发、闸门 lane）；references/07 只写迁移场景的循环装配约定，机制引用它 |
| 本文 references/ 的 02 / 04 / 06 / 07 | REA、质量闸门、决策树、执行循环各工序详述；正文只引用不复制 |

## 1. 理论 → 可执行规则映射

| # | 理论（出处） | 规则 |
|---|---|---|
| R1 | test oracle 理论（测试预言） | 原系统基准是唯一有权判定对错的真源；一切验收以「实现 vs 基准」对账为准 |
| R2 | 特征化测试（Feathers, *Working Effectively with Legacy Code*） | 重写前录金样样本锁行为，重写后逐条对账；无金样不得宣称「行为一致」 |
| R3 | 服务端授权（OWASP） | 授权裁决只在 API 层；前端显隐是 UX 不是安全；权限矩阵逐格生成测试 |
| R4 | Goodhart 定律 | 传感器（闸门/阈值/断言）禁改；降阈值 / skip / 静音 = 禁用动作 |
| R5 | 闭环控制 / MAPE-K（本仓 engineering/AGENTS.md 公理） | 每个动作必须属于某闭环；无测量证据的结论不算感知 |
| R6 | 先减后加（熵减） | 退役清单与迁移清单同权；零使用/死屏幕先裁掉再迁移 |
| R7 | 重建非搬迁 | 数据留原地，界面/逻辑/连接/权限全部重建；无自动迁移工具 |
| R8 | 知识外化 | 裁决/修复经验必须落库（ruling 落档、公约反馈回路）；不落库 = 白干 |

## 2. 工作流（六阶段，闸门隔离，未过不得进阶）

| Stage | 动作 | 产出 | 闸门 | 失败回退 |
|---|---|---|---|---|
| 0 身份/主数据盘点 | 回答三问：身份从哪来、主数据真源、QA 可绑定性 | 一页契约 | 裁决人签字 | 缺任一 → 停，不进 1 |
| 1 REA/基准抽取 | 静态解析 × 动态使用 → 交汇点清单（详见 references/02） | 清单、契约基线、金样 | 契约评审 | 契约未落纸 → 禁止编码 |
| 2 分类 | 逐流/逐屏过决策树（→references/06）；验收分层（parity/wired）定稿 | 分类表 | 分类评审 | 标准未定 → 不进 3 |
| 3 骨架+公约绑定 | 生成骨架；四分层与权限矩阵落地（references/03） | 代码骨架、矩阵 | 编译+单测绿 | 模板未过公约反馈回路 → 手写 |
| 4 实现 | 逐工单：REQ→DES→TDD→DEP，小步可逆 | PR、运行日志 | PR 闸门 | 修复即复测 |
| 5 基准对账 QA | 黑盒对账 + 平价审计（→references/04） | 审计报告 | 交付闸门 | 差异走三分：修实现/改基线/ruling |

## 3. 输出 Schema（核心三件）

```yaml
交汇点登记行: "ID | 事件/控件 | 摘录 | 归层(获取/处理/绑定/渲染) | 权限? | 使用频率 | 决策 | 关联流"
契约基线:     { status_contract: [...], forbidden_arcs: [...], enum_contracts: {...}, field_contracts: [...], drift_register: [] }
平价判定:     COVERED | PARTIAL | GAP | DESCOPED   # 判定必须带 file:line 或已执行用例号
```

## 4. 停止准则（写死，不许靠感觉）

1. 无测量证据（file:line 或用例号）的行不得判 COVERED。
2. 金样全过，或差异已入漂移登记并三分处置。
3. parity/wired 分层逐条标注完毕。
4. decision_pending 清零或已升级裁决人。
5. 回滚预案成文并演练。

## 5. 自检清单（交付前逐条过，任一否即退回）

- [ ] 基线落纸先于编码；死代码已审计（实现+单测+零调用点 = PARTIAL）
- [ ] 权限矩阵逐格有测试（含负向/IDOR）
- [ ] 只进不出的 artifact 均有留存策略 + 容量上限
- [ ] gap 复查跑过：归属矩阵无无主项、悬空引用清零（references/08）
- [ ] 双实现并存处已收敛或明确分工
- [ ] 每个关闭项贴了测量证据

## 6. 失败模式库（症状 → 根因 → 规则）

| # | 症状 | 根因 | 规则 |
|---|---|---|---|
| PPM-1 | 新项目重现同类缺陷 | 生成模板未吸收修复史 | 先做公约反馈回路（重生成 diff 验证）再用模板 |
| PPM-2 | 验收标准扯皮 | parity/wired 未开工前定 | 标准分层进计划文档，事后只按文档判 |
| PPM-3 | 中途大返工 | 身份模型中途更换 | Stage 0 定死；换 = 专项工单 |
| PPM-4 | 假完成（死 bean 入库） | 只看实现+单测 | 必查零调用点/双实现/只进不出三漂移 |
| PPM-5 | 排期失控 | 无校准数据 | 动作数→工单数→人天折算；无历史先跑 1 条流原型计时 |
| PPM-6 | 验收卡死 | decision_pending 无主 | Stage 5 前指定裁决人；超时 fail-safe + 升级 |
| PPM-7 | 发完单才发现需求漏 | 覆盖只对账「实现 vs 基线」，没对账「源资产 vs 工单归属」 | 每批发单前跑 gap 复查（references/08）：归属矩阵 + 悬空引用扫描 |

## 7. 新项目落地清单

- [ ] Stage 0 三问落纸 + 裁决人指定
- [ ] 基线/金样/交汇点清单三件套入库
- [ ] 验收分层定稿；权限矩阵定稿
- [ ] 闸门就位且对执行者只读
- [ ] release 计划含回滚

## 8. 支持文件（references/）

| 文件 | 内容 |
|---|---|
| 00-overview.md | 总览：核心原则、快速决策（UI 选型/Flow 去向）、术语表 |
| 01-migration-process.md | 六阶段详述与排期实证 |
| 02-rea-and-inventory.md | REA 两条证据线、交汇点登记表、契约基线、金样 |
| 03-target-architecture.md | 决策引擎、前端四分层、权限模型、能力补偿 |
| 04-quality-gates.md | 测试分层、CI 闸门、平价审计、必查漂移 |
| 05-checklists-and-templates.md | 开工清单、每流 checklist、验收模板 |
| 06-decision-tree.md | 决策树 D1–D28（含权限分级 D28） |
| 07-agent-execution-loop.md | agent 执行循环装配与多 lane 并行 |
| 08-source-tracing.md | 批量 gap 复查：对账三角、悬空引用扫描、隐性规则挖掘、死代码判据 |
| conventions.md | 公式/连接器映射、鉴权、韧性模式 |
| platform-constraints.md | code app 约束与许可（带时效标注） |
