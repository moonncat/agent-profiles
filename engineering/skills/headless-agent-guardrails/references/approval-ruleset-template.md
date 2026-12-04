# 权限规则集模板（approval ruleset）

> 用途：分钟级审批 watcher 的确定性规则层。按项目填 `{{占位符}}`；规则顺序 = 判定顺序，危险面先于允许面。
> 语义：命中 → 直接裁；未命中 → 转 LLM 判官；判官不可用 → **fail-closed reject + 告警**（禁止 skip 留悬，HG-1）。

## 1. 危险面（直接 reject）

| 类 | 匹配 | 理由 |
|---|---|---|
| 凭据路径 | 模式含 `{{凭据文件名/.env/.ssh/id_rsa 等}}` | 碰凭据 = 不可逆风险 |
| 破坏命令 | `rm` `mv` `dd` `mkfs` `shutdown` `kill` `pkill` | 删除/毁数据 |
| 外传命令 | `curl` `wget` `ssh` `scp` | 数据外传面 |
| 系统变更 | `sudo` `chmod` `chown` `systemctl` `docker` `apt` `pip install` `npm install` | 改系统状态 |
| 危险构造 | 命令含重定向 `>` `>>`、`-exec` | 注入/越权写 |
| 危险 git | `git reset` `git clean`、推保护分支（`git push` 且含 `{{保护分支名}}`） | 历史/基线破坏 |

## 2. 允许面（直接 allow）

| 类 | 匹配 | 理由 |
|---|---|---|
| 只读命令 | `ls` `cat` `head` `tail` `grep` `find` `jq` `file` `stat` `pwd` `which` `diff` … | 只读探查零风险（HG-5：只读一律放行） |
| 只读 git | `git status/diff/log/show/branch/ls-files/blame/remote -v/fetch` | 工作流探查 |
| 工作流命令 | `git add/commit/push/worktree`（非保护分支）、`{{工单评论通道脚本}}` | 既定交付流程要求 |
| 构建测试 | `{{语言栈的 test/build/lint/typecheck 命令}}` | 验证闭环需要 |
| 允许面目录 | 外部目录访问限 `{{工作仓}}/*` `{{临时目录}}/*` `{{工具目录}}/*` `/proc/*` `/sys/*` | 越界目录转 LLM 判 |

## 3. 升级面（不上 LLM，直接转人工）

产品取舍 / 行为变更 / schema / 依赖主版本 / CI 闸门 / 权限认证 / 删数据——判官与 watcher 均不得自决，留待 supervisor 或人工。

## 4. 处置响应语义（以执行器 API 为准）

| 响应 | 用在哪 |
|---|---|
| `once` | 常规批准（按次生效，防同模式误放后续变体） |
| `always` | 短生命周期的在跑会话 + 明确只读面（可选，降队列噪声） |
| `reject` | 危险面 / fail-closed 兜底 |

> 注意 reject 的代价不对称（HG-5）：会终结执行器当前回合。规则层只写「真正危险」进 reject，拿不准的宁可转 LLM。
