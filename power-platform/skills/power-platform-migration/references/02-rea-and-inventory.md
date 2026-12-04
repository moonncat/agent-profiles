# 02 · REA 与资产盘点：代码 × 界面 → 交汇点清单

> REA（逆向工程）= 两条证据线交叉定位「逻辑交汇处」，产出迁移工单与迁移前行为基线。
> **原系统基准**（test oracle，学界译：测试预言，业界亦称 oracle）= 迁移前的原系统——导出定义 + 实际行为，唯一有权判定对错的真源。**不是 Oracle 数据库。**

## 概述

| 线 | 手段 | 产出 |
|---|---|---|
| 静态（当前代码） | 解决方案导出解析（customizations.xml / solution.xml）；canvas 用 `pac canvas unpack` 解 .msapp 为 YAML；流定义解析 | 组件清单（表单 / 视图 / 命令 / Web 资源 / 流）、契约基线 |
| 动态（实际使用的界面） | 使用分析 / 应用遥测；关键流程人工走查录像 | 死屏幕 / 从未触发的公式 / 隐藏控件清单 → **退役，不迁** |

**先减后加**：动态线的价值是暴露没人在用的东西。退役清单和迁移清单同等重要。

## 1. 交汇点：定义与登记表

**交汇点 = UI 事件与业务逻辑的接缝**：

- Canvas / 模型驱动：事件处理器公式（`OnSelect` / `OnChange` / `OnVisible`）
- 流：触发器 / 动作边界

一行登记 = 一张迁移工单：

```
交汇点ID | 事件/控件(或流触发器) | 公式/动作摘录 | 归层(获取/处理/绑定/渲染) | 权限? | 使用频率 | 决策(迁/退役/重写) | 关联流
```

### 示例：一条公式拆出四行

源公式（Canvas `btnSubmit.OnSelect`）：

```powerfx
If(Role="Admin",
  ClearCollect(colItems, Filter(Expenses, Status=drpStatus.Selected.Value));
  Navigate(frmDetail, None, {Item: First(colItems)}))
```

| 交汇点ID | 摘录 | 归层 | 权限? | 决策 |
|---|---|---|---|---|
| X-012 | `Role="Admin"` | — | ✅ 真边界 | 迁 → API 强制 + 矩阵测试 |
| X-013 | `Filter(Expenses, …)` | 数据获取 | — | 迁 → `GET /api/v1/expenses?status=` |
| X-014 | `First(...)` 转换 | 数据处理 | — | 迁 → TS 纯函数 + 金样对账 |
| X-015 | `Navigate(frmDetail, …)` | 渲染控制 | — | 迁 → 路由跳转 |

> 拆层规则详见 [03 · 前端四分层](03-target-architecture.md#2-前端四分层)。

## 2. 契约基线模板

从原系统基准落纸的唯一真源；QA 对账逐条比对它。字段 / 状态 / 枚举三类契约 + 漂移登记：

```yaml
contract_baseline:
  source: <solution 导出文件>          # 溯源
  extracted: {{日期}}
  status_contract:                    # 状态机：合法状态 + 禁行弧
    states: [DRAFT, SUBMITTED, IN_PROGRESS, RETURNED, APPROVED, REJECTED, CLOSED]
    forbidden_arcs:                   # 明确「不允许」的迁移，防实现乱跳
      - {from: REJECTED, to: APPROVED}
      - {from: CLOSED,   to: IN_PROGRESS}
  enum_contracts:
    expense_category: [TRAVEL, MEAL, OFFICE, OTHER]
  field_contracts:                    # 逐字段：类型 / 可空 / 取值域 / 默认值
    - {entity: expense, field: amount,      type: decimal, nullable: false, min: 0}
    - {entity: expense, field: currency,    type: string,  nullable: false, default: "HKD"}
    - {entity: expense, field: category,    type: enum,    ref: expense_category}
  drift_register: []                  # 迁移中发现的「实现 ≠ 基准」逐条登记
```

**漂移登记条目格式**：

```
D-<n> | 发现日期 | 契约条目 | 基准说 | 实现做 | 判定(bug/契约错/裁决) | 处置 | 复测证据
```

## 3. 特征化测试（golden master）

迁移前锁行为，重写后对账——没有它，「行为一致」只能人肉验收。

| 步骤 | 做法 |
|---|---|
| 1 取样 | 从交汇点清单挑高风险项（金额计算、状态流转、校验规则） |
| 2 录制 | 在原系统跑「输入→输出」对照样本（截图 / 导出 / 遥测均可） |
| 3 落库 | 样本进版本库：`golden/<交汇点ID>.json` |
| 4 对账 | 新实现跑同组样本，逐条比对；差异 → 漂移登记 |

### 示例样本

```json
{
  "case": "X-014 first-expense-selection",
  "input":  {"expenses": [{"id": "E1", "status": "SUBMITTED"}, {"id": "E2", "status": "DRAFT"}], "filter": "SUBMITTED"},
  "expected": {"id": "E1"},
  "captured_from": "原系统实测 {{采集日期}}"
}
```

## 4. 退役判据

命中任一即列入退役清单（不迁）：

- 动态线显示零使用 / 仅历史使用
- 从未触发的公式、隐藏控件、死屏幕
- 功能已被其他系统取代
- 迁移后目标形态无对应能力且业务无诉求（→ DESCOPED，ruling 落档）
