# 传感器合同：指标口径 + 取数映射 + 脚本伪代码

> 原则：**只从工单账本取数**（issue/PR/评论），不读调度器/执行器内部日志——账本是权威审计面，跨项目跨栈可移植。内部日志里的原始信号（进程卡死等）一律用账本代理信号替代。

## 1. 指标口径表

| 指标 | 定义 | 健康线（默认，可校准） | 异常动作 |
|---|---|---|---|
| 闭环时滞 median | 已关闭工单 created→closed 小时数中位数 | < 24h | 查派发漏 / 澄清反复 |
| 闭环时滞 p90 | 尾部 | ≈ 3× median | 找滞留工单逐个归因 |
| open 数 / 滞留 | open 总数；open 且超 N 天无评论 | ≤ 5 / 少量 | 堆积先压误差再接新需求 |
| 返工率 | `rework:` 类指令数 ÷ `review:` 类通过指令数 | ≤ 0.2 | 超了查需求澄清与规格质量 |
| 派发延迟 | 首条通过指令 → 首条派发记录 的小时差 | < 2h（中位数） | 超时视为调度卡点 |
| 卡死代理 | 指令后超 48h 无派发记录 / open 超 7 天无评论 | 0 | 执行器卡死或饿死，走排障 |
| CI 红率 | 未通过闸门数 ÷ 闸门总数（标签或 checks） | 低且稳定 | 查测试质量/环境抖动 |
| 需求 gap 率 | 新单中「补缺/收编」类占比 | 趋降 | 超标=需求理解系统性偏差，走源头 |

## 2. 取数映射（工单账本 API，GitHub/Gitea/Jira 等价）

| 数据 | 端点语义 | 注意 |
|---|---|---|
| 工单全量 | 按编号逐个枚举（列表端点常被 PR 挤占分页） | PR 过滤用「pull_request 字段真值」，不是键存在性 |
| 评论时间线 | 每单评论列表（created_at + body） | 机器指令前缀（review:/rework:/dispatch:）落在评论正文 |
| CI 状态 | PR 标签或 commit checks | 标签法零权限成本 |
| 滞留 | 由 created/最后评论时间推算 | 不依赖任何运行史 |

## 3. 传感器脚本伪代码合同（可照抄逻辑）

```text
for repo in {{仓库清单}}:
    nums = probe_max_number(pages)          # 只为探上界
    parallel for n in 1..nums:              # 并发取（逐号 GET × 2 请求，串行会超时）
        issue, comments = get(n), get_comments(n)
    for each issue:
        if pull_request 真值: 归 PR 桶
        else:
            cycle_h.append(closed - created)          # 仅已关闭
            review_n += count(comments, 'review: passed')
            rework_n += count(comments, 'rework:')
            dispatch_lag += first(dispatch:) - first(review:)
            stale if age > {{滞留阈值}}d or idle > {{滞留阈值}}
    聚合 percentile(0.5/0.9) → snapshot
write snapshot JSON (rolling keep {{留存份数}}, 删旧)   # 只进出自查：容量上限+自动清理
```

硬约束：① 单仓失败不拖垮整轮（异常归桶 `error`）；② 单请求超时 ≤ 15s；③ 快照滚动留存（如 8 份），不许无限堆积。

## 4. 代理信号对照（缺内部日志时怎么判）

| 内部日志信号 | 账本代理 | 代理的局限 |
|---|---|---|
| 执行器进程卡死 | 指令后超时无派发/无产出评论 | 只能发现「影响交付的卡死」，瞬时卡死不计 |
| 派发器延迟 | 指令→派发记录时间差 | 依赖派发记录落评论（流水线机制应保证） |
| 调度 tick 健康 | — | 不覆盖（本就不属二阶回路，归调度器硬化技能） |
