# 03 · 目标架构：决策引擎 + 四分层前端 + 权限后端收拢

> 设计文档形态约定：表格 + 接口签名，代码最小化。

## 概述

| 模块 | 职责 | 替代的原平台成分 |
|---|---|---|
| API 网关 | 统一入口，OpenAPI 自动生成 | 各流分散入口 |
| 工作流引擎 | 状态机 + 规则配置 + 事件总线 | 全部审批动作流 |
| 动作注册表 | 可组合小步：validate → updateState → notify → audit | 834 个离散动作 |
| 集成适配器 | 一个外部系统一个 bean（SAP / Graph / 报表导出…） | 集成类流 |
| 通知引擎 | 模板驱动 + 定时提醒（SLA） | 通知类流 + 监控流 |
| 数据层 | 自管存储（schema as code）+ 审计 | Dataverse |
| 前端 | React PWA / code app，四分层 | Canvas / 模型驱动界面 |

## 1. 后端：决策引擎模式

**原则**：流程逻辑进配置（YAML / DB），不进代码；每个状态变更先审计后生效；事件解耦副作用。

```java
public enum RequestStatus { DRAFT, SUBMITTED, IN_PROGRESS, RETURNED, APPROVED, REJECTED, CLOSED }
public enum ActionType   { SUBMIT, APPROVE, REJECT, RETURN, RESUBMIT, REOPEN, CLOSE, WITHDRAW, REASSIGN }

// 核心裁决入口 —— 替代全部审批动作流
public interface ApprovalEngine {
    /** 校验→副作用→状态迁移→审计→发事件；一条动作 = 一条可组合链 */
    ApprovalResult evaluate(Request req, ActionType action, ActorContext ctx);
}

// 规则配置（唯一真源，人和程序都可读）
public interface ChainConfig {
    RoleConfig getRole(String role);                 // role.action → next + side_effects
    List<NotificationRule> getNotifications(ActionType a, RequestStatus s);
}
```

配置示例（节选）：

```yaml
approval_chain:
  roles:
    - id: DEPT_OWNER
      actions:
        approve: { next: FINANCE, on_complete: NOTIFY_REQUESTOR }
        reject:  { next: REQUESTOR, reason_required: true }
        return:  { next: REQUESTOR, comment_required: true }
  sla:
    DEPT_OWNER: { warning_hours: 24, overdue_hours: 48 }
  delegation: { enabled: true, max_depth: 1, holiday_calendar: "default" }
```

## 2. 前端四分层

| 层 | 职责 | 技术落点 | 测试方式 |
|---|---|---|---|
| 数据获取 | 唯一触网点；分页 / 重试 / 信封解包 | API client + query 缓存（TanStack Query / SWR） | 契约测试（对 OpenAPI schema） |
| 数据处理 | 纯函数：业务规则、转换、校验 | selectors / validators | 单测 + 金样对账 |
| 数据绑定 | 状态 ↔ 视图模型映射 | contexts / store（Zustand 等） | 集成测试 |
| 渲染控制 | 纯组件、条件渲染、路由 | 组件库（Fluent UI / MUI） | 组件测试 + 快照 + a11y |

目录示例：

```
src/
├── services/       # 数据获取：api.ts、expenseService.ts…
├── validations/    # 数据处理：businessRules.ts、requestSchema.ts…
├── contexts/       # 数据绑定：AuthContext、store/
├── components/     # 渲染控制：纯组件
└── pages/          # 渲染控制：路由页
```

层间规则（用模板仓 lint 强制）：

1. 渲染层不直连 API；数据处理层不 import UI。
2. 一条 Power Fx 公式拆四层各归其位（拆法示例见 [02 §1](02-rea-and-inventory.md#1-交汇点定义与登记表)）。
3. 新项目从模板仓生成目录 + lint + 各层测试骨架，规范不靠记忆。

## 3. 权限模型：后端收拢

**API 层是唯一授权裁决点**；前端显隐只是 UX。数据层（ORM / 原安全角色）做兜底。

### 3.1 权限矩阵（唯一真源，测试由此生成）

```yaml
permission_matrix:
  - role: FINANCE
    resource: expense
    actions: { approve: allow, reject: allow, return: allow, withdraw: deny }
    conditions: { amount_lte: 50000 }     # ABAC 条件
  - role: REQUESTOR
    resource: expense
    actions: { create: allow, submit: allow, approve: deny }
    conditions: { owner_only: true }      # 水平越权防线（IDOR）
```

### 3.2 接口签名

```java
// 裁决：每个写操作入口必须过这一层
public interface Authorizer {
    void check(ActorContext ctx, String resource, String action, Map<String,Object> attrs);
}

// 前端渲染随动：只回答「你能做什么」，不做安全判定
// GET /api/v1/me/capabilities → {"expense": ["create","submit"], "menu": ["..."]}
```

### 3.3 Power Fx 权限表达式二分

| 原表达式性质 | 处置 | 测试 |
|---|---|---|
| 真安全边界（角色判断、数据归属） | 迁到 API 强制 | 权限矩阵逐格正向 + 负向断言（含 IDOR）→ API 契约测试，进 CI 门禁 |
| 纯 UX 提示（灰显、友好提示） | 留渲染层 | 只验「显隐随 capabilities 变化」，不计安全 |

## 4. Power Automate 迁 Java：触发与能力补偿

| 原触发 / 能力 | Java 落点 | 注意 |
|---|---|---|
| 定时 / 轮询触发 | @Scheduled / Quartz | 时区、防重叠执行 |
| 事件触发 | 插件 / 业务事件 → MQ 解耦 | 别让数据层同步调 Java 长逻辑 |
| 请求触发 | REST 端点 | 自建鉴权、验签、幂等 |
| 连接器 | 见 [公约速查 §3](conventions.md#3-连接器映射) | 连接器 ≠ 1:1 API：分页 / 重试 / 状态语义要自己写 |
| 重试 / 死信 / 限流 | 自建（重试退避 + 熔断 + 幂等键） | 平台隐性帮你做的，全部补回 |
| 长运行编排 | 自管状态机 + 落库 | 原平台流限 30 天、历史留 28 天 |
| 审批中心 / 人机交互 | 混合保留或中间路线 | 体验难硬搬；见 [平台约束](platform-constraints.md#4-中间路线) |
