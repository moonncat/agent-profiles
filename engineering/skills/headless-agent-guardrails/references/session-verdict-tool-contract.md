# 会话判活工具状态机合同（W4~W7 判色）

> 配合 SKILL.md §2 使用。本合同可照抄为脚本；`{{占位符}}` 按项目填值。设计目标：判型机筛自动化，人工只看异常色。

## 1. 运行形态

| 项 | 约定 |
|---|---|
| 输入 | 会话 id 列表，或 `--multi` 批查调度域内全部会话 |
| 输出 | 每会话一行：`会话id  判色  依据`；末行汇总 `# N sessions, M need attention` |
| 退出码 | 0 = 全部正常；1 = 有 WEDGE/SPIN/ERR 需处置（可作 watchdog 信号） |
| 阈值 | `WEDGE_MINUTES`（默认 45）、`SPIN_MINUTES`（默认 10），环境变量可调，按项目工具实际时长定标 |
| 消息读取 | 走执行器会话消息端点（裸路径版本；若存在双路由，以实测落库的那条为准），列表时间旧→新，尾部取末 N 条 |

## 2. 判色状态机（伪代码，按序短路）

```
function judge(msgs):
    if msgs 为空:            return EMPTY   # 新会话，勿据此判死活
    m = msgs 最后一条
    age = now - m.时间戳(优先 start/created，回退 completed)
    tools = m.parts 中 type==tool 的部件
    texts = m.parts 中 type==text 且非空白的部件
    completed = m.时间.completed
    tokens = m.info.tokens

    # W7 流中断：零产出 + tokens 全零 + 完成戳悬空
    if 无 tools 无 texts and not completed and tokens.input==0 and tokens.output==0:
        return WEDGE  "provider 流中断签名"
    # W6 推理空转：零产出（超短阈值=空转，超长阈值升 WEDGE）
    if 无 tools 无 texts:
        if age > WEDGE_MINUTES: return WEDGE "零产出悬空"
        if age > SPIN_MINUTES:  return SPIN  "纯 reasoning 空转，续跑令处置"
        return RUNNING "回合新启"
    # W4 工具悬空：尾部工具 running/pending 超阈值
    for p in tools 从尾部反查:
        if p.state.status in (running, pending):
            return (age > WEDGE_MINUTES) ? WEDGE : RUNNING
    # W5 响应挂死：工具已 completed 但消息完成戳悬空超阈值
    if not completed and age > WEDGE_MINUTES:
        return WEDGE "响应挂死签名"
    return OK
```

⚠️ 消息部件形态随执行器版本漂移：检测须同时认「独立 part」与「tool 类调用」两种形态，并以真实样本回归（HG-3 同因）。

## 3. 恢复端点合同（W4/W5/W7）

| 步 | 动作 | 生效判据 |
|---|---|---|
| 1 | abort 终止会话回合 | 工具态转 error+completed（回执 ≠ 生效，须回读） |
| 2 | sleep ≥2 秒 | — |
| 3 | 重发续跑消息（内容 = 续跑令模板） | 消息列表出现新 user 条目 |
| 4 | 复测 | 判色转 OK 且出现首个落盘产出 |

批量形态：多会话并发按上表逐个走；单会话客户端超时离场属正常（fire-and-forget，回合照跑），勿重发免双跑。

## 4. 续跑令模板（W6 专用，v2 实证版）

```
续跑工单 {{工单号}}。硬约束：本轮推理输出限 {{N}} 字以内，先动手后解释；
第一个动作 = 把 {{微任务：写盘一个文件}} 完成并立即提交（里程碑增量提交，之后每完成一步提交一次）；
一次一个工具调用，严禁并行；禁用 edit/write 类写盘工具，用 shell heredoc 整文件读改写；
push 用 {{凭据 helper 配方}}，禁止自行搜寻凭据；完成后按 {{状态机锚约定}} 交还。
```

要点：约束必须给**可验证的首个动作**（写盘即提交），不给态度性指令（「动手优先」类实测连续复发）；同会话第二次空转即升级人工接管，不无限重试。
