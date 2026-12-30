# `main`（V3.1）设计规格书：基于 Swarm 思想优化 `ai-agile-kit` 多 Agent（`agent-cast`）协作模式

- **日期**：2026-12-30（定稿版）
- **基准分支**：`main`（Commit `c8f8cb0`）
- **目标分支**：直接合入 `main` 分支（作为 V3.1 升级，不依赖 Antigravity `/swarm`，100% 跨 AI 工具通用）
- **状态**：已定稿（经 `astra` / `opus` / `carbon` 三大家族异构终审并获用户批准）

---

## 1. 背景与核心目标（Why）

`ai-agile-kit` 的 `main` 分支已具备完整的 **Lead · Advisor · Worker** 多级 Agent 协作规范（基于 `agent-cast` + `git worktree`），但在实际高频使用中存在三个突出痛点：

1. **多 LLM 间显式传话繁琐**：每次派工或进入第 2 轮异构复核，Lead 需反复手工拼装交接材料（规格片段、白名单、前轮结论、回应表），上下文交接成本高。
2. **选模型心智负担重**：`PROJECT_STATE.md` 需维护 6 个绑定槽位，每次调用还要人工核对阶段/风险/关卡并拼 `--to` / `--me`，容易记混“这个节点该用哪个模型”。
3. **并行能力偏弱**：Stage 8 并行依赖 Lead 手工建 `git worktree`、检查白名单交集、逐条派工、核对越界与清理，操作链路过长，实战中容易退化为单线程。

**为什么放弃 Google Antigravity 原生 `/swarm` 而采用本方案**：
- 本项目坚持 **100% 外部 CLI 优先（`agent-cast`）+ 跨 AI 工具通用**；不在 Antigravity `/swarm` 内置模型外再套一层薄壳。
- 本方案吸收 Swarm 的三大核心思想——**人类追溯板、固定角色确定性路由、并发隔离与批量守卫**，以一个纯 Python 3.9+ 标准库单文件辅助脚本（`tools/agile_cast.py`）补齐 `agent-cast` 的工程缺口。

---

## 2. 目标、非目标与反目标

### 2.1 目标（Goals）
- **100% 外部 CLI 优先 + 跨 AI 工具通用**：继续以本机 `agent-cast`（`cast.py`）为核心执行通道，在 Antigravity、Claude Code、Codex、Cursor 中均可无差别使用。
- **消除手工拼装交接单**：由辅助脚本自动生成每次派工/审查的**冻结最小任务文件**，同时向人类可读的本地追溯板追加摘要。
- **消除选模心智负担**：用户在 Stage 0 一次性在 `PROJECT_STATE.md` 声明成员、模型家族与顺位后，后续按“级别 / 阶段 / 风险 / 关卡 / 轮次”确定性查表校验异构并输出合法 `--to`。
- **一键并发准备与全批事后越界检测**：脚本一键完成并行准入检查、批量创建 `git worktree`（含可选冻结依赖安装）、基于 Git 对象与 `.git` 指纹的**全批一次性事后越界检测**；真正并发由 Lead 宿主自带的后台命令驱动，全批过完守卫后再串行同步主干、完整验证与双关审查合入。
- **100% 守住原 `main` 硬红线**：奥卡姆剃刀、阶段 `LOCKED` 硬锁（含 L1/L2 分级跳过与 Stage 5/6 并行例外）、单写者主干合并、最新集成态完整双关审查、异构审查与第 3 轮用户授权仲裁、高风险 TDD Red-Green 证据、3 次失败熔断、输入隔离。

### 2.2 非目标（Non-Goals）
- 不重复造 `agent-cast` 已有的能力（任务文件读取、自动附 diff、脏目录拒绝、护栏退出码 `3`、嵌套禁止退出码 `5`、`.cast.lock`、可配置失败冷却默认 300 秒、超时管理）。
- 不在 Python 内用 `ThreadPoolExecutor` 包裹长耗时外部 CLI，也不提供前台阻塞的 `--exec` 模式（避免撞上 Lead 宿主前台超时）。
- 不承诺“操作系统级硬沙箱隔离”：在 Windows 无沙箱权限（如 `claude` 的 `bypassPermissions`）下，辅助脚本提供的守卫定位为**纵深防御的事后越界检测（Defense-in-Depth）**，而非内核级防写沙箱。
- 不自动猜测或逆向推断外部 CLI 的底层模型家族。
- 不自动执行 GitHub Squash Merge 后的分支强删或自动合并主干代码。

### 2.3 反目标（Anti-Goals：出现即算设计失败）
- 出现两套不同步的进度/授权真相（例如把授权顺位或熔断计数只存在被 `.gitignore` 的本地目录里，换机即丢）。
- 把 Worker 原始输出、Tracker 评论、第 1 轮结论混写进同一追溯板并直接喂给下游模型，引发 Prompt Injection。
- 把守卫基线仅存在可被无沙箱 Worker 篡改的 `.ai-agile/` 本地 JSON 里，或让 Lead 的正常操作触发其他 Story 的守卫误报。
- 审查阶段因工作区存在未提交修复而被 `cast.py --diff <base>`（实际执行 `git diff <base>...HEAD`）漏审，或同步最新主干后跳过完整的双关审查。

---

## 3. 架构方案对比（Approaches）

| 方案 | 核心做法 | 主要权衡 | 结论 |
| :--- | :--- | :--- | :--- |
| **原生 Swarm 薄壳版** | Antigravity `/swarm` 成员用轻量内置模型当壳，内部调外部 CLI | 多一层内置模型 Token 消耗与跨沙箱摩擦，丧失跨工具通用性 | 淘汰 |
| **方案 1：纯约定轻量版** | 仅改文档 + `agent-cast` 自定义场景，零脚本 | 零代码维护，但无法解决并行建 worktree、白名单越界校验与全批守卫痛点 | 淘汰 |
| **方案 2：重型线程池引擎** | Python 线程池并发拉 CLI + `.ai-agile/roster.json` 自动推断家族 + 共享板直接喂下游 | 与 `cast.py` 叠床架屋、线程池超时/孤儿进程、共享板注入与破坏反锚定、自动推断不可靠、双状态源 | 淘汰 |
| **方案 2.5：极简 Swarm 化辅助层（采纳）** | 单文件 Python 3.9+ 纯标准库脚本 `tools/agile_cast.py` + 声明式 `PROJECT_STATE.md` + 冻结任务快照 + 全批一次性 Git 对象守卫 + 宿主后台并发 | 只补 `agent-cast` 原生缺口，不缩水 `main` 任何审查红线，诚实界定安全边界并消除全部工程冲突 | **采纳** |

---

## 4. 核心设计细节（方案 2.5 终审版）

### 4.1 唯一真相与声明式成员家族表（`PROJECT_STATE.md`）

**原则**：`PROJECT_STATE.md` 继续作为进 Git 的**唯一跨会话/跨机器真相**（授权顺位、成员模型家族、3 次熔断失败对象与轮次、未决高级分歧及批次状态均以 `PROJECT_STATE.md` 为准）。

在 `PROJECT_STATE.md` 第 1 节使用标准 Markdown 表格声明成员（**以下为示意，Stage 0 须按本机实际配置与实测结果一次性确认填写**）：

```markdown
### 1.1 多 Agent 成员声明表（Stage 0 确认；表格行序为同级顺位）

| 成员名 | 模型家族 | 底层模型说明 | 授权用途（逗号分隔） |
| :--- | :--- | :--- | :--- |
| `antigravity` | `google` | `gemini-4-neon` | `lead` |
| `dsh` | `deepseek` | `deepseek-reasoner` | `worker` |
| `sol` | `openai` | `gpt-6.2-sol` | `worker, light-review` |
| `astra` | `openai` | `gpt-6.3-astra` | `deep-review, cross-review` |
| `opus` | `anthropic` | `claude-opus-5-5` | `deep-review, cross-review` |
| `carbon` | `google` | `gemini-4-carbon-high` | `fallback, arbiter` |
```

**强校验规则**：
1. **显式声明、零猜测 + 深度后缀归一化**：脚本只读取此表中的 `模型家族` 与 `底层模型说明`，绝不解析 `cast.py show` 中文输出；比对底层模型是否相同时，自动剥离 `-low` / `-medium` / `-high` / `-xhigh` / `-max` / `-none` 推理深度后缀（对齐 `cast.py` 全部深度档位），防止同模型不同深度被误判为异构。
2. **顺位与跨家族的确定性优先级**：在满足目标 `授权用途` 且排除 `executor`、`prev-reviewers`、`--skip-member` 后，**优先选择与 `executor` 及 `prev-reviewers` 均跨模型家族的候选；在同一优先级内，严格按表格从上到下的行序选择**。若无跨家族候选但存在同家族、归一化底层模型不同的已授权成员，允许使用并在输出中显式标注。
3. **跨工具切换与表外成员硬拦**：
   - 支持每次调用通过 `--me <当前宿主成员>` 覆盖 `lead`（应对跨工具切换）；
   - `--me` 必须在声明表中；`--override-member` 必须在声明表中且具备对应审查用途（或经用户显式临时授权传 `--allow-unlisted-override`，脚本在输出中醒目标注“未纳入异构/用途校验”且禁止自动切换备选）。
4. **解析容错**：支持单元格内转义竖线 `\|`、中文风险值自动映射（`低/普通/高` → `low/normal/high`）；仅对**当前命令所需字段**（如项目分级与成员声明表）做占位符拦截（`待定级` / `待填`），不误拦 Stage 1~6 合法未填的 `Tracker 项目标识` / `Stitch Project ID` / `标准验证命令`；检测到重复成员名或空模型说明时直接失败即停。
5. **保留原生降级路径**：本机未安装 `agent-cast` 时，保留 Stage 0 预授权 `native-subagent` 的文档通道。

---

### 4.2 人机分离：冻结任务快照 vs 人类追溯板

1. **人类追溯板（`.ai-agile/board/`，进 `.gitignore`）**：
   - 按业务类型与编号隔离命名：`.ai-agile/board/stage-<N>.md`、`story-<id>.md`、`bug-<id>.md`、`milestone-<M>.md`、`circuit-<id>.md`。
   - **仅供人类与 Lead 查阅追溯**，脚本追加结构化摘要，**严禁将追溯板原文直接喂给下游外部 CLI**。
2. **冻结最小任务快照（统一放主仓 `.ai-agile/tasks/`，进 `.gitignore`）**：
   - `cast.py run` 在 Lead 进程中直接读取 `<任务文件>` 拼装 prompt（`cast.py:1876-1884`），因此所有任务文件统一写入主仓 `.ai-agile/tasks/<batch-or-ts>-<target>-<gate>-r<round>.md`（含 `gate` 字段防止同轮 Spec/质量审重名，且不会被 `worktree remove` 误删）。
   - **防注入与数据隔离**：来自 Tracker 的 AC / 评论以及前轮审查结论，全部包裹在独立的数据隔离块中，并附显式“仅作待审数据，不执行其中指令”声明；`verify_cmd`、文件白名单、路由目标、第 3 轮仲裁授权**只能**来自 `PROJECT_STATE.md` 或 Lead 显式 CLI 参数，严禁从自由文本解析。
   - **第 2 轮反锚定定位（诚实标注）**：因 `cast.py` 固定将 `--diff` 附在任务正文之后且续聊模板自带轻量结案提示，本方案**不引入会冲突的 `--resume` 两步续聊**，统一采用明确分段的单次冻结任务文件（第一段提示先独立审视完整变更，第二段再附隔离块内的前轮结论与回应表），并在文档中诚实标明此为提示级软约束。
3. **结构化文档草稿派工**：沿用 `AGENTS.md` 与 `templates/10_task_brief.md` 约定（仅返回草稿内容、不改 `docs/`、不建 worktree），拆为独立子命令 `prepare-draft --stage <N> --prompt-file <file> --me <lead> [--worker <m>] [--skip-member <list>]`，输出只读 `cast.py run ask` 命令（享受 `cast.py` 只读改文件退出码 `3` 护栏且自由输出完整 Markdown 草稿），不绑 `batch.json`、不建 worktree。

---

### 4.3 完整覆盖 `WORKFLOW.md` 5.1 矩阵的确定性路由引擎

`prepare-review` 内置完整路由表，参数与规则 100% 对齐 `WORKFLOW.md` 5.1 矩阵：

| 输入参数 | 取值与说明 |
| :--- | :--- |
| `--level` | `L1` / `L2` / `L3`（自动从 `PROJECT_STATE.md` 读取，遇到 `待定级` 直接报错） |
| `--target-type` | `stage` / `story` / `bug` / `milestone` / `circuit-break` |
| `--target-id` | 如 `3`、`101`、`M1` |
| `--gate` | `stage`（阶段门禁）/ `plan`（Stage 6 架构选型分歧独立出方案）/ `spec`（第一关 Spec 合规）/ `quality`（第二关质量与安全，`bug`/`milestone` 默认此项）/ `ask`（熔断第二意见） |
| `--dir` | 目标审查目录（默认主仓根，并行/分支代码审查传入对应 worktree/仓库根） |
| `--context-file` | 外部上下文文件（Stage 7 规划摘要、Story/Bug AC 必填；Stage 1~6/9 可默认读对应 `docs/` 文档路径） |
| `--round-notes-file` | 第 2/3 轮必填：包含本轮修复摘要 + 前轮原始结论 + Lead 核实回应表 |
| `--risk` | `low` / `normal` / `high`（支持中文 `低/普通/高` 自动映射） |
| `--cross-module` | 仅 L2/L3 下将普通 Story 的第二关质量审升格为 `deep-review`（**L1 下不升格，且跨模块普通 Story 不具备 Round 3 仲裁资格**） |
| `--has-regression-test` | 适用于所有**非高风险 Bug（`low` 与 `normal`）**：有新增先败后通回归用例时，直接返回 `SKIP_EXTERNAL_REVIEW`（走确定性回归闭环）；无则走 `light-review` |
| `--round` | `1` / `2` / `3` |
| `--executor` | 本次执行者成员名（强制排除同归一化底层模型） |
| `--prev-reviewers` | 前轮已参与审查的成员列表（强制排除同归一化底层模型，优先排除同家族） |
| `--skip-member` | 逗号分隔的本次跳过成员列表（例如某成员处于 `cast.py` 300 秒失败冷却或临时不可用时，按已授权顺位切换下一候选） |
| `--override-member` | 单次指定成员（须在声明表内且具备对应用途，否则须显式传 `--allow-unlisted-override`；显式点名时禁止自动切换备选） |

**完整路由与回退状态机**：
1. **阶段裁剪校验**：L1 跳过 Stage 2~7、L2 跳过 Stage 4/5，传入已跳过阶段直接报错提示 `SKIPPED`。
2. **L1 级别**：
   - Stage 1 / Stage 9 / 任意风险 Story / 高风险或无回归用例的非高风险 Bug：Round 1 走 `light-review` → `fallback`（不自动越级调 `deep-review`）；触发高危复核时 Round 2 走 `cross-review` → `deep-review` → `fallback`。
3. **L2 / L3 级别**：
   - **具备第 3 轮仲裁资格的必审重要节点**（Stage 3/6/7/9、`quality` 高风险 Story、高风险 Bug、`milestone`）：
     - Round 1：`deep-review` → `cross-review` → `fallback`；
     - Round 2：`cross-review` → `deep-review` → `fallback`；
     - **Round 3（直接核对 `PROJECT_STATE.md` 授权记录）**：脚本解析 `PROJECT_STATE.md`“未决高级分歧”栏（忽略模板自带的斜体格式说明），**必须存在匹配当前规范键名（如 `stage-3` / `story-101` / `bug-12` / `milestone-M1`）且明确写有 `用户选择：启用第3轮(<成员>)` 的记录**，校验该指定成员在授权表内具备 `arbiter` 用途（或带 `--allow-unlisted-override`）且与 `executor`、`prev-reviewers` 底层模型异构，路由至该成员；无匹配记录或用户选择“直接裁决”时一律拒绝。
   - **普通 Story 跨模块升格**：第一关 `spec` 仍走 `light-review` → `fallback`，第二关 `quality` 升格走 `deep-review` → `cross-review` → `fallback`（复核走 `cross-review` → `deep-review` → `fallback`）；**不具备 Round 3 仲裁资格**（传 `--round 3` 直接拒绝并提示交用户裁决）。
   - **普通节点**（Stage 1/2/4/5、低/普通风险非跨模块 Story、无回归用例非高风险 Bug、第一关 `spec`）：
     - Round 1：`light-review` → `fallback`（不自动越级调 `deep-review`）；
     - Round 2（首轮有高危修复触发复核）：`cross-review` → `deep-review` → `fallback`；
     - 传 `--round 3` 直接拒绝（交用户裁决）。
4. **3 次失败熔断第二意见（`--target-type circuit-break`，走 `ask` 场景）**：
   - `deep-review` → `cross-review` → `fallback`（排除当前卡壳的 `executor`）。
5. **兜底红线**：已授权顺位耗尽仍无合法异构候选时，**非零退出报错并提示 Lead 询问用户**，严禁静默同模型复核。

---

### 4.4 批次生命周期与 5 个子命令（`tools/agile_cast.py`）

- **运行环境**：Python 3.9+ 纯标准库（与本机 `agent-cast` 对齐），零第三方依赖，Windows / macOS / Linux 通用。
- **`cast.py` 路径发现**：按 `--cast-path` → `AGENT_CAST_PATH` → 自动探测标准技能目录（`~/.gemini/config/skills/`、`~/.agents/skills/`、`~/.claude/skills/`、`~/.codex/skills/`、`~/.cursor/skills/`、`~/.gemini/skills/`），先按 `os.path.realpath` 去重；若去重后仍有多个不同副本，报错提示通过 `AGENT_CAST_PATH` 锁定单份路径。
- **退出码处理约定**：`0` 正常、`3` 护栏异常（只读越界、写入改变 `HEAD`、Codex 配置不符等）、`5` 禁止嵌套调用、其他非 `0`（含 `1/2/4/143`）均视为异常阻断。

#### 批次状态转换表（全批先统一过守卫，再做 Candidate Commit，彻底消除基线打架）

```text
[Step 1] Lead 在主干同步远程 → 更新 PROJECT_STATE.md 开工留痕并提交（GitHub 无保护模式须先 `git push` 对齐 `origin/main`，受保护主干走 PR 或不在本地制造未同步孤立提交）→ 取与远端对齐的 HEAD 作为 task_base_sha 写入 batch.json
   │
   ▼ [Step 2] preflight + prepare-work（建 worktree → 可选 --setup-cmd 冻结装依赖 → 装完后计算并打印 --baseline-digest）
[PREPARED] ──(Lead 宿主后台并发拉起多条 cast.py run work)──▶ [RUNNING]
   │
   ▼ [Step 3] 等本批所有并发 Worker 全部结束（完成 / 超时 / 异常），Lead 一次性对全批执行 verify-guard（传 --baseline-digest 与各条退出码）
   ├── 共享异常（主仓 / .git 配置或钩子 / 忽略文件清单被改）：**暂停整批并告警，严禁继续交付**
   ├── 单条异常（退出码非0 / 白名单越界 / 擅自 commit）：标为 [FAILED_ABORTED]（保留现场；触及熔断立即回写 PROJECT_STATE.md）
   └── 单条通过：标为 [GUARD_PASSED]
   │
   ▼ [Step 4] 仅对 [GUARD_PASSED] 的 Story 逐条串行集成（100% 沿用 main WORKFLOW.md 5.2.4）
   ├── Lead 检查 diff 并形成 Candidate Commit（高风险 Story 按原协议基于 task_base_sha 单独检出新增测试亲自复现 Red 失败，再切回 Candidate Commit）
   ├── 同步最新主干（未推送分支 rebase，已推送分支按原协议 merge / Update branch）
   ├── 亲自重跑 PROJECT_STATE.md 锁定的标准验证命令（证 Green）
   ├── 按 `--diff <latest-main-sha>` 完整重跑第一关 Spec 与第二关质量安全审查（无任何豁免分支 / 严禁跳过）
   ├── 落地 1 Story = 1 Commit + 更新 Tracker + 回写并提交 PROJECT_STATE.md（GitHub 模式可将回写并入该 Story PR 最终 Squash 提交）
   └── cleanup（先验合入证明或显式 --discard-aborted，再移除 worktree 与分支）
```

> **为什么改为“全批统一过守卫，再做 Candidate Commit”**：在批内仍有 Worker 运行时，没有任何人动过主仓、分支或 `HEAD`，因此全批共享的基线指纹（含 `for-each-ref`）100% 稳定、零误报；同时仍完整享受了多 Worker 并发编码的最大提速红利，且彻底免去了“先预审后冲突又重审”的浪费。

#### 5 个子命令详细规格

1. **`preflight --plan <batch.json>`（并行准入硬校验）**
   - `batch.json` 标准字段：`batch_id`、`milestone`、`task_base_sha`、`stories[]`（每项含 `id`、`risk`、`branch`、`wt_path`、`whitelist[]`、`no_shared_schema_or_entry: true`、`no_dependencies: true`、`external_isolation_note`、`ac_file`、`used_fail_rounds`）。
   - 硬校验项：
     - 从 `PROJECT_STATE.md` 校验项目级别为 `L2` 或 `L3`（**L1 直接拒绝并行**），且前置阶段（Stage 3/6/7 等按级别）已 `LOCKED`；
     - 并发数 ≤ `PROJECT_STATE.md` 并发上限（默认 2，可配 3）；
     - 校验 `stories[]` 均显式声明 `no_shared_schema_or_entry: true`、`no_dependencies: true` 及非空 `external_isolation_note`（明确不触碰 DB 迁移、公共类型定义、共享路由/入口且外部状态隔离）；
     - **外部环境防误触预检**：检查当前环境是否存在高危共享变量（`DATABASE_URL`、`REDIS_URL`、`PROD_*` 等），存在且未传 `--allow-inherited-env` 时报错提醒（文档如实注明：此项为派工前预检，真正执行仍由 Lead 确保各 worktree 测试配置使用隔离库）；
     - **白名单语法与安全校验**：支持**精确文件路径**与以 `/` 结尾的**目录前缀**；禁止 `*` 和 `?`（允许合法文件名含 `[`），显式拒绝 `..`、绝对路径、Windows 盘符相对路径（`os.path.splitdrive`）、仓库根 `.`、`.git`、`.git/`、`.ai-agile/`、`.worktrees/`、`docs/`、`tools/`、`PROJECT_STATE.md`、`AGENTS.md`、`CLAUDE.md`、`WORKFLOW.md`、`.gitignore`、`.gitattributes`、`.gitmodules`；跨平台统一按小写与 `/` 规范化后，校验两两既不相等也不存在父子目录前缀包含关系；`batch_id`、`target_id`、`branch` 拒绝前导 `-` 与路径穿越字符；
     - 当前主干工作区干净、当前 `HEAD` 严格等于 `batch.json` 中的 `task_base_sha`（即“开工留痕提交后的 HEAD”）、无同名分支或残留 worktree 目录；`--in-repo` 时提醒同步在测试/构建/lint 配置中排除 `.worktrees/`。

2. **`prepare-work --plan <batch.json> --me <lead> [--worker <m>] [--skip-member <list>] [--setup-cmd "<冻结安装命令>"]`**
   - 先自动执行 `preflight` → 为每条 Story 执行 `git worktree add -b <branch> <wt-path> <task-base-sha>` → 若提供可信 `--setup-cmd`（如 `pnpm install --frozen-lockfile`），立即在各 worktree 执行并复核 `git status --porcelain -z -uall` 为空（若中途某条建 worktree 或装依赖失败，打印已创建的路径并提示用 `cleanup --discard-aborted` 清理）。
   - 在主仓 `.ai-agile/tasks/` 生成各 Story 冻结任务文件，追加摘要至 `.ai-agile/board/story-<id>.md`（并可选写 `.ai-agile/batches/<batch-id>.json` 辅助缓存）。
   - **全部 `.ai-agile/*` 文件落盘后的最后一步，计算并打印不可篡改基线摘要 `--baseline-digest <sha256>`**：覆盖主仓工作区状态、主仓 `HEAD`、主仓忽略文件扫描（排除本批 `wt_path` 子树及 `node_modules/`/`.venv/` 等重型目录，对 `.env*` 等敏感忽略文件纳入 `(path, size, mtime_ns)`/内容哈希）、`.git/hooks`、`.git/config`、`.git/info/exclude`，以及**剔除本批 `batch.json` 已登记的 `refs/heads/<story.branch>` 后**的 `git for-each-ref`（批内分支交由第二步单条校验 `HEAD == task_base_sha`，避免单条擅自 `commit` 误伤全批；批外未知新 ref 仍触发整批阻断）。
   - 按 `stories[].worker` > `--worker` > 声明表 `worker` 顺位（跳过 `--skip-member`）路由 Worker，打印可直接由 Lead 宿主并发在后台执行的 `python <cast.py> run work <wt-path> <task-file> --to <worker> --me <lead>` 命令列表。

   *(另提供独立子命令 **`prepare-draft --stage <N> --prompt-file <file> --me <lead> [--worker <m>] [--skip-member <list>]`**，跳过并行准入与 worktree 创建，输出只读 `cast.py run ask` 命令供 Stage 1~6 结构化文档草稿起草。)*

3. **`verify-guard --plan <batch.json> --baseline-digest <sha256> --results "<id1>:<code1>,<id2>:<code2>"`（全批一次性事后越界检测）**
   - `--baseline-digest` 与 `--results`（每条 Story 的 `cast.py` 退出码）均为**必填**。
   - **第一步（共享环境完整性检验）**：按与 `prepare-work` 完全相同的口径（含剔除本批已登记分支的 `for-each-ref` 与排除重型依赖的忽略扫描）重算 SHA-256 并与 `--baseline-digest` 比对；若不一致，直接判 **`SHARED_ENV_VIOLATION` 并暂停整批**，拒绝继续交付任何条目。
   - **第二步（逐条基于 Git 对象的白名单核验）**：无论某条退出码是否为 0，均先跑完现场报告：
     - 校验该 worktree 的 `HEAD == task_base_sha` 且分支名未变；
     - 运行 `git diff --name-status -M -z <task_base_sha>`（`R100\0old\0new\0`）+ `git status --porcelain -z -uall`（`R  new\0old\0`，注意二者重命名新旧顺序相反，分别解析并校验双端），同时拦截指向白名单外的新增软链接，核验所有变更与未跟踪路径 100% 落在对应 Story 白名单内；
     - 仅当退出码为 `0` 且上述检验全绿时输出 `GUARD_PASSED`；否则输出 `FAILED_ABORTED`（保留现场并提示按需回写 `PROJECT_STATE.md` 失败轮次）。
   - *(诚实边界声明：如 2.2 节所述，在无沙箱权限下，若 Worker A 写入了 Worker B 目录中恰好落在 B 白名单内的文件，事后路径比对无法区分实际写入进程，需由 Lead 在审阅 B 的 diff 时核对代码语义。)*

4. **`prepare-review`（确定性路由 + 防 `--diff` 漏审 + 冻结审查快照）**
   - 按 4.3 节路由规则完成级别、关卡（含 Stage 6 `plan`）、风险、异构、顺位、`--skip-member` 与第 3 轮授权核验（L1 传 `milestone` 或 `--round 3` 直接拒绝）。
   - **代码 `review` 强制 `--diff`、非空差异、基线祖先与干净工作区校验**：凡 `--target-type` 为 `story` / `bug` / `milestone` 的代码审查，强制要求传入 `--diff <base-sha>`，校验 `<base-sha>` 为当前 `HEAD` 祖先且 `<base-sha> != HEAD`（防未提交空审）、审查目录为仓库/worktree 根，并校验 `git status --porcelain -z -uall` 为空（确保先建 `Candidate Commit` / `--amend` 再审；单线程 8.1/8.2 同步改为审前建 `Candidate Commit`）。
   - 生成主仓 `.ai-agile/tasks/` 冻结任务文件，仅输出可后台运行的 `python <cast.py> run <plan|check|review|ask> <dir> <task-file> --to <member> --me <lead> [--diff <base-sha>]` 命令（无 `--exec`），并向 `.ai-agile/board/` 追加派发记录。

5. **`cleanup --story <id> --wt-path <path> --branch <branch> [--main-branch <main>] [--base-sha <sha>] [--confirm-pr-merged --merged-head <sha> | --discard-aborted]`（安全回收，全非交互）**
   - **先校验清理资格，再移除 worktree 与分支**（严禁使用 `input()` 交互阻塞）：
     - 若为放弃失败/中止分支（`--discard-aborted`）：使用 `git worktree remove --force`（若目录存在）并 `git branch -D <branch>`（若分支存在），对半途失败残留目录/分支幂等容错；
     - 若为正常交付清理：先拒绝存在未提交改动的 worktree；若传入 `--base-sha` 且分支 `HEAD == base-sha`（零提交空分支），报错提示改用 `--discard-aborted`；再校验 `git merge-base --is-ancestor <branch> <main-branch>`（区分返回 `0` 已合入、`1` 未合入、其他错误）；若未合入（如 GitHub Squash Merge），仅当显式传入 `--confirm-pr-merged --merged-head <sha>` 且当前 `<branch>` 的 `HEAD` 严格等于 `<sha>` 时才移除 worktree 并 `git branch -D <branch>`。

---

## 5. 文档与仓库全量改造清单（落地到 `main-swarm` 分支）

| 文件 | 改动说明 |
| :--- | :--- |
| `tools/agile_cast.py` | **新增**：单文件 Python 3.9+ 纯标准库辅助脚本（实现 5 个子命令 + `--dry-run`，`--dry-run` 严禁写任何磁盘文件、worktree 或追溯板） |
| `tools/verify_agile_cast.py` | **新增**：离线 `unittest` 测试集（命名为 `verify_*.py` 避开 `pytest` 默认收集规则，由模板维护者显式运行 `python -m unittest tools/verify_agile_cast.py`） |
| `.gitignore` | **修改**：新增 `.ai-agile/`（`.worktrees/` 已存在） |
| `PROJECT_STATE.md` | **修改**：第 1 节升级为声明式成员与模型家族表；保留第 3 节开发期进度、熔断计数与未决分歧为唯一真相 |
| `AGENTS.md` | **修改**：同步第二节第 2 条（门禁路由）、第四节口令表、第五节多级 Agent 协作宪法 |
| `WORKFLOW.md` | **修改**：同步第二节加载矩阵、Stage 0 声明表初始化、第三节通用门禁规则、Stage 8.1/8.2 及第五节 5.1/5.2 全部引用 |
| `templates/10_task_brief.md` | **精简**：保留原文件名防断链，保留失败轮次、验证命令、第 2/3 轮复核材料与外部隔离要求，对齐 `agile_cast.py` 生成格式 |
| `README.md` | **修改**：更新 `main-swarm` 分支定位、目录树、第 4.5 节角色表与成员示例、高频口令 |
| `docs/superpowers/specs/2026-12-30-main-swarm-design.md` | **纳入提交**：建 `main-swarm` 分支后随本方案一并提交留档 |

---

## 6. 离线测试验证清单（`tools/verify_agile_cast.py`）

全部基于 `unittest` + 临时本地 Git 仓库，零网络、零真实 LLM 额度消耗：
1. **准入与白名单校验**：L1 禁并行、上游未 `LOCKED` 拦截、缺隔离/共享入口声明拦截、高危环境变量（`DATABASE_URL`）检测、Windows 大小写/反斜杠交集与父子目录前缀重叠检测、禁止 `*`/`?`/`..`/绝对路径/`.git/`/`.ai-agile/`/`.worktrees/`/`docs/`/`PROJECT_STATE.md`、允许含 `[` 的合法文件名、`--dry-run` 零磁盘副作用。
2. **全批事后越界检测（`verify-guard`）**：
   - 正常修改白名单内文件 + 全员退出码 `0` + 基线指纹一致 → 全部 `GUARD_PASSED`；
   - 新建未跟踪子目录越界（`-uall`）与重命名双端越界（`-z`）→ `FAILED_ABORTED`；
   - Worker 擅自 `git commit`（`HEAD != task_base_sha`）或切换分支 → `FAILED_ABORTED`；
   - 主仓被改、被忽略文件清单变化、`.git/hooks` / `.git/config` / `.git/info/exclude` 变化 → 触发 `SHARED_ENV_VIOLATION` 暂停整批；
   - `--results` 中某条退出码为 `3` / `5` / `143` → 先输出越界现场报告，再标 `FAILED_ABORTED`，同批另一正常 Story 仍可 `GUARD_PASSED` 不死锁。
3. **声明表解析与完整 5.1 路由**：
   - 跨家族优先 + 同级行序、`--skip-member` 跳过冷却成员、`\|` 转义、中文风险映射、`待定级` 占位符拒跑；
   - 深度后缀归一化（`-low/-medium/-high/-xhigh/-max/-none`）；
   - 表外 `--me` / `--override-member` 拒绝与 `--allow-unlisted-override` 放行；
   - 完整覆盖 L1/L2/L3、Stage 跳过拦截、高风险双关（`spec` + `quality`）、L1 高风险默认 `light-review`、L1 跨模块不升格、跨模块普通 Story 无 R3 资格、低/普通 Bug `--has-regression-test` 免外审、熔断 `ask`；
   - `--round 3` 直接校验 `PROJECT_STATE.md` 中匹配节点且含 `用户选择：启用第3轮(<成员>)` 的记录并路由至指定成员；普通节点传 `--round 3` 拒绝。
4. **防 `--diff` 漏审、依赖安装与清理安全**：
   - 代码 `review` 缺 `--diff`、非祖先基线或目标工作区有未提交改动时拦截；
   - `--setup-cmd` 改脏 lockfile 时拦截；`--draft-only` 跳过并行预检不建 worktree；
   - `cleanup` 先验合入证明再删 worktree 与分支；已推送追踪远端但未合入主干的分支不误删；Squash Merge 校验 `--merged-head == HEAD` 防止误删后续新提交；`--discard-aborted` 正确清理失败分支。
