# 硬杀留档与预算收口 · 脚本伪代码合同

> 复现材料包：照抄结构、替换 `{{占位符}}`。适用于任何「调度器以 timeout 强杀子任务」的执行封装。

## 1. 三层预算常量（同一处定义、互相注明约束）

```python
HARD_KILL_S  = {{9000}}                    # 外部硬杀上限（任务配置 timeout_sec）
RUN_BUDGET_S = HARD_KILL_S - {{300}}       # 整轮硬预算：留收口余量（≤ 硬杀上限 - 300s）
WAIT_CAP_S   = {{8000}}                    # 单点等待上限（< RUN_BUDGET_S）
START = now()                              # 每轮独立进程，入口即轮起点
```

## 2. 等待收口（双上限 + 兜底分支可达）

```python
def wait_with_cap(op, label):
    wait_start = now()
    # 双上限：单点上限 与 整轮剩余预算，保证兜底分支在硬杀前可达
    deadline = min(wait_start + WAIT_CAP_S, START + RUN_BUDGET_S)
    while now() < deadline:
        r = op.poll()
        if r:
            return r
        sleep({{60}})
    post_fallback(label, waited_min=(now() - wait_start) // 60)   # 兜底通知必须能打出来
    return None
```

## 3. 主循环预算闸（到点 break，余量留收口）

```python
for item in queue:
    if now() - START > RUN_BUDGET_S:
        log(f"run budget {RUN_BUDGET_S}s reached — defer rest to next tick")
        break
    process(item)
```

## 4. 硬杀留档（执行封装）

```python
try:
    out = run(cmd, capture=True, timeout=HARD_KILL_S)
except TimeoutExpired as e:
    # 多数运行时的超时异常对象携带硬杀前的部分输出（bytes 或 str 皆有可能，统一转码）
    o, er = decode(e.stdout), decode(e.stderr)
    record(status="timeout", result=(o + ("\n[stderr]\n" + er) if er else "")[:RESULT_CAP])
    raise
record(status="ok" if out.code == 0 else "failed", exit_code=out.code, result=out.text[:RESULT_CAP])
```

## 5. 功能探针（验收，不看代码看记录）

```python
# 构造必超时任务：先产出标记再睡死
job = probe_job(cmd="echo PARTIAL_MARKER; echo ERR_MARKER >&2; sleep 999", timeout=1)
rec = run_job(job)
assert rec.status == "timeout"
assert "PARTIAL_MARKER" in rec.result and "ERR_MARKER" in rec.result
```

验收口径：探针通过 = 留档生效；探针失败 = 执行封装仍在丢现场，回到 §4。
