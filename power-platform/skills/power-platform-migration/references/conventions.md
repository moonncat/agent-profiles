# 公约速查：公式映射、连接器映射、韧性模式

> 跨项目通用约定。目标栈示例取 Java（Spring Boot）与 C#（Dataverse 插件）；TS 侧同理。

## 1. 公式映射（Power Fx → Java / C#）

| 类别 | Power Fx | Java | C# |
|---|---|---|---|
| 字符串 | `trim(x)` / `toLower(x)` | `x.strip()` / `x.toLowerCase()` | `x.Trim()` / `x.ToLower()` |
| 字符串 | `substring(s, a, n)` | `s.substring(a, a+n)` | `s.Substring(a, n)` |
| 字符串 | `concat(a, b)` | `a + b` / `String.format` | `$"{a}{b}"` |
| 字符串 | `split / join` | `split / String.join` | `Split / string.Join` |
| 数组 | `first(arr)` / `last(arr)` | `findFirst()` / 末位取值 | `.First()` / `.Last()` |
| 数组 | `contains(arr, item)` | `arr.contains(item)` | `arr.Contains(item)` |
| 对象 | `addProperty / getProperty` | `map.put / map.get` | 索引器 |
| 日期 | `utcNow()` | `Instant.now()` | `DateTime.UtcNow` |
| 日期 | `addDays / addHours` | `plusDays / plusHours` | `AddDays / AddHours` |
| 日期 | `formatDateTime(d, fmt)` | `DateTimeFormatter` | `ToString(fmt)` |
| 逻辑 | `if / and / or / not` | 三元 / `&&` / `\|\|` / `!` | 同 Java |
| 空值 | `coalesce(a, b)` | `a != null ? a : b` | `a ?? b` |
| 空值 | `empty(x)` | `x == null \|\| x.isEmpty()` | `string.IsNullOrEmpty(x)` |

## 2. 转换模式

| 模式 | Power Fx 形态 | 目标形态 |
|---|---|---|
| 空安全取值 | `if(and(not(empty(f)), not(equals(f, null))), f, 'Unknown')` | `coalesce(f, "Unknown")` |
| 日期运算 | `addDays(utcNow(), 7)` | `now().plusDays(7)` |
| 数组过滤 | `filter(items, equals(item()?['status'], 'Active'))` | `stream().filter(...)` / `.Where(...)` |
| 分组 | Power Fx 无原生 groupBy（需多流） | `Collectors.groupingBy` / `.GroupBy` |

**注意**：Power Fx 的空串 ≠ null；日期无时区语义。迁移时逐条确认，差异入漂移登记。

## 3. 连接器映射

| Power Automate / 平台连接器 | Java | C# | 备注 |
|---|---|---|---|
| Dataverse | Dataverse Web API (OData) 或 JPA（数据已迁时） | Dataverse SDK | 服务主体 + 证书优于 secret |
| Outlook / O365 / Teams / OneDrive / SharePoint | Microsoft Graph | Microsoft.Graph | app-only 下 `/me` 改 `/users/{id}`；邮箱类用 Exchange App RBAC 限定范围 |
| HTTP / 自定义连接器 | 直调后端 REST | HttpClient | 本来就是 REST 包装 |
| Approvals（审批连接器） | 自建服务 | 自建服务 | 无直接等价物 |
| SQL Server | Spring Data JPA | Entity Framework | 直连 |
| Blob / Queue Storage | Azure SDK for Java | Azure.Storage | |
| Planner / Excel Online | Microsoft Graph | Microsoft.Graph | |

每个连接器迁移四段 checklist：**发现**（列出全部调用点 / 鉴权 / 变换）→ **实现**（适配器 + 鉴权 + 韧性）→ **测试**（mock 单测 + 真连集成 + 错误场景）→ **文档**（API 参考 / 配置 / 排障）。

## 4. 鉴权模式

| 场景 | 模式 | 关键点 |
|---|---|---|
| 调 Graph / Dataverse | OAuth2 客户端凭据 + 证书 | 证书轮换优于 secret 轮换；最小权限 |
| 对外暴露 API | JWT（自建或 Entra） | 身份模型 Stage 0 定死，中途更换是最大返工源 |
| 第三方系统 | API Key | 与业务凭据隔离，独立配置项 |

```java
public interface TokenProvider { String getToken(); }   // 封装获取/缓存/刷新
```

## 5. 韧性与错误处理

| 能力 | 约定 | 最小实现 |
|---|---|---|
| 重试 | 指数退避 + 抖动，只对可重试错误 | `@Retryable(maxAttempts=3, backoff=@Backoff(multiplier=2))` |
| 熔断 | 外部依赖隔离，降级返回 | `@CircuitBreaker(fallbackMethod=...)` |
| 幂等 | 写操作带幂等键，重复请求不重复生效 | `Idempotency-Key` 头 + 去重表 |
| 死信 | 重试耗尽进死信队列，人工/定时补偿 | DLQ + 告警 |
| 超时 | 每个外部调用显式超时 | 连接 / 读取分开设 |

**统一错误信封**（所有 API 一致，QA 断言它）：

```json
{
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "amount must be >= 0",
    "field": "amount",
    "traceId": "…"
  }
}
```

**响应信封**（列表统一含分页，防「只回前 N 条」类缺陷）：

```json
{ "data": [ ... ], "page": { "number": 0, "size": 50, "totalElements": 123 } }
```
