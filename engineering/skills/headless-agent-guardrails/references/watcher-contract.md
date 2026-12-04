# 分钟级审批 watcher 脚本合同（伪代码）

> 用途：无 LLM 调度器每 1~3 分钟 tick 一次的审批/提问处置脚本。照此合同重写即可落地，不依赖原项目代码。
> 硬性要求：幂等、fail-closed、dry-run 零写入、审计留痕（缺任一即不合格）。

```text
输入: 执行器 API base、规则集(见 approval-ruleset-template.md)、LLM 判官端点(可选)
状态: decided[请求id] (环形截断 ≤200 条)、audit.log(追加,设容量上限与归档)

run_once():
    # --- 提问队列兜底(工具应已禁用,这里只清漏网) ---
    for q in GET /question:
        if q.id in decided: continue          # 幂等
        if DRY_RUN: print("DRY reject", q); continue
        POST /question/{q.id}/reject
        decided.append(q.id)
        audit(q, verdict=reject, reason="question兜底:自主决策继续")
        向工单/会话留指引评论("按既有授权自主决策继续;工程决策留 decision 记录,产品类列入待裁")

    # --- 审批队列 ---
    for p in GET /permission:
        if p.id in decided: continue
        verdict = rules(p)                     # ①确定性规则层
        if verdict is None:
            verdict = judge_llm(p)             # ②LLM 判官(模糊面)
            for _ in 1..N:                     #    轮内重试,勿等下个 tick
                if verdict is not None: break
                verdict = judge_llm(p)
        if verdict is None:                    # ③fail-closed,禁止 skip(HG-1)
            verdict = reject, reason="judge-unavailable fail-closed"
        if DRY_RUN: print("DRY", verdict, p); continue
        POST /session/{p.sid}/permissions/{p.id} {response: once|reject}
        decided.append(p.id)
        audit(p, verdict, reason, issue上下文)
        verdict==reject → 告警到人工频道 + 工单留证评论

judge_llm(p):
    请求体强制 response_format={"type":"json_object"}   # 消解析失败(HG-4)
    期望输出 {"verdict":"approve|deny","reason":"≤40字"}
    解析失败/超时 → 返回 None(交给上层 fail-closed)
```

## 合同要点

| 要点 | 要求 | 编号 |
|---|---|---|
| 幂等 | 一切处置按请求 id 判重；双层节拍同 id 只生效一次 | — |
| fail-closed | 判定失败必须落地 reject + 告警，禁止「保持 pending 下轮再说」 | HG-1 |
| 重试位置 | 轮内重试（秒级），不把失败留给下个 tick（分钟级放大楔死） | HG-1 |
| dry-run | `--dry-run` 零写入：不 POST、不写 state/audit、只打印 | — |
| 审计 | 每次处置写：时间、请求 id、会话 id、请求内容、裁决、依据、工单元数据 | — |
| 容量 | audit 与 state 设上限/归档（谁清理/触发条件/不清理后果三问有答案） | — |
| 退出码 | 脚本自身异常不非零退出（watchdog 语义：空输出=无事） | — |

## 验收测试（落地必跑）

1. 规则表单测：只读/危险/模糊三类样本逐条断言（≥10 条）。
2. fail-closed 桩测：stub 判官恒失败 → 断言 reject 落地 + 审计有 fail-closed 标记。
3. 幂等桩测：已决 id 二次运行零 POST。
4. dry-run 桩测：队列有样本时 dry-run 零 POST、state/audit 零写入。
5. 真实样本回归：构造一条 pending 审批请求，跑一次真实 run，复核队列归零。
