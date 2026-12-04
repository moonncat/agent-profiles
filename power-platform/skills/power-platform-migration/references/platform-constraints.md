# 平台约束速查

> **时效标注：as of 2026-11**。平台能力迭代快，使用前重查 Microsoft Learn 对应页面。

## 1. Power Apps code app 约束（2026-02 GA）

| 项 | 约束 |
|---|---|
| 开发 | VS Code + Node + Git + Power Apps CLI；React / Vue / TS；发布为受治理资产 |
| 环境开关 | 每环境需管理员在管理中��� → 环境 → 设置 → 产品 → 功能开启；多环境用环境组 / 规则批量 |
| 许可 | 最终用户需 **Power Apps Premium**（规模化前先核算总账） |
| 治理保留 | Entra 认证、1500+ 连接器（JS 直调）、DLP、条件访问、共享限制、租户隔离、Solution + Pipelines ALM |
| 不支持 | Power Platform Git 集成（源码自管 Git）、Power Apps for Windows、Power BI 数据集成（PowerBIIntegration）、SharePoint 表单集成、移动 player、离线、嵌入为组件 |
| 源码考古 | `pac canvas unpack` 把 .msapp 解成 YAML（屏幕 / 控件 / 公式 / 数据源可读）——REA 静态线的基础 |

## 2. 迁移本质提醒

- **重建不是搬迁**：数据留原地（Dataverse / SharePoint），界面 / 逻辑 / 连接 / 权限全部重建；无自动迁移工具。
- 数据连接不随迁：逐个重建并重授权（同意对话框 / 管理员同意抑制策略适用）。
- Canvas 的 2000 行 delegation 截断在代码栈消失，但**分页要自己写**——顺手修掉「静默只取前 N 行」的历史缺陷。

## 3. app-only 授权边界（Power Automate → Java 时）

- 服务主体 + 证书可行面广（Dataverse 原生、Graph application 权限）。
- 但管理类 API 有相当比例操作**仅支持用户委派**（含 cloud-flow 查询、Power Pages 等）——按服务主体设计全盘方案前，逐操作核对支持矩阵。
- 「作为管理员」操作需要管理权限的服务主体 / 管理应用注册。
- 连接器 action 与底层 API 不是 1:1：分页、重试、状态语义原是平台代劳，Java 侧全部自建（清单见 [03 · 能力补偿](03-target-architecture.md#4-power-automate-迁-java触发与能力补偿)）。

## 4. 中间路线

Power Automate 企业级负载的微软官方迁移目标是 **Azure Logic Apps Standard**（有正式迁移指南）：

| 方案 | 保留 | 自管 | 适合 |
|---|---|---|---|
| Logic Apps Standard | 连接器生态、托管重试 | 代码化编排、VNet、CI/CD | 复杂编排但不想全裸写 |
| 纯 Java 替换 | 无 | 全部 | 逻辑稳定、负载高、安全敏感、Java 栈团队 |
| 混合保留 | 人机交互重的流（审批卡片、通知） | 核心引擎 | 审批中心体验难复刻的场景 |

## 5. 许可与成本对照

| 项 | 迁移前（平台） | 迁移后（代码栈） |
|---|---|---|
| 用户许可 | Power Apps / Power Automate Premium 按用户 | 无平台许可 |
| 新增成本 | 连接器 / 流运行配额 | 服务器 + 运维 + 自建能力（重试 / 监控 / 安全） |
| 核算要点 | Premium 用户数 × 年 | 基础设施 + 开发维护人天；先算总账再定全量迁移 |
