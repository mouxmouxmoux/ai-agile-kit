# AI-Agile Kit 使用说明书（V3.1）

> 一套跨 AI 工具通用（Antigravity / Codex / Cursor / Claude Code）的 **Spec-Driven（规格驱动）+ Human-in-the-Loop Gate（关卡制人机协同）+ 奥卡姆剃刀 + 多级 Agent 协作（Lead · Advisor · Worker · Swarm 化 `agent-cast` 辅助层）** 敏捷研发模板库。

---

## 目录
- [一、核心理念：为什么这套方法有效？](#一核心理念为什么这套方法有效)
- [二、首次准备（仅需做一次）](#二首次准备仅需做一次)
- [三、新项目快速启动（3 步上手）](#三新项目快速启动3-步上手)
- [四、逐阶段实战操作手册（Stage 0 ~ Stage 9）](#四逐阶段实战操作手册stage-0--stage-9)
- [五、多级 Agent 协作机制与 Swarm 化辅助层（V3.1 升级）](#五多级-agent-协作机制与-swarm-化辅助层v31-升级)
- [六、高频口令速查表（直接复制）](#六高频口令速查表直接复制)
- [七、实战 FAQ 与避坑指南](#七实战-faq-与避坑指南)
- [八、模板库文件职责总览](#八模板库文件职责总览)
- [九、版权与开源协议](#九版权与开源协议)

---

## 一、核心理念：为什么这套方法有效？

AI 写代码最容易翻车的 4 个原因：**没聊清需求就乱写、长对话忘记上下文、顺手加一堆没用的功能、写完代码不测或自卖自夸**。本模板库用 6 个轻量机制彻底治本：

1. **奥卡姆剃刀（砍多余）**：如无必要，勿增实体。砍掉伪需求、多余路由、重型架构和无效流程（不拆细碎子 Task、不填工时），但绝不削减权限隔离、数值精度、时区和安全底线。
2. **关卡制防偷跑（控节奏）**：每个阶段门禁环节必须经过 **“按 `PROJECT_STATE.md` 预设审核档位（普通阶段走一般审核、L2/L3 重要节点直接走重要节点审核）执行清单它审并经 Lead 核实汇报 → 你明确回复定稿”** 并在 `PROJECT_STATE.md` 标为 `LOCKED` 后，才允许进入下一阶段。
3. **单一事实来源（零漂移）**：上游定稿即冻结，下游只做增量细化；开发期以 `PRD + UI/Stitch + Tech Spec` 为唯一真相，改代码前先同步文档。
4. **融合 Superpowers 编码纪律（保质量）**：进入编码阶段后，高风险逻辑（权限/状态机/精度）强制先写失败测试再写实现（TDD Red-Green），复杂 Story 先列微计划，交付前必经 **Spec 合规 + 代码质量** 双阶段审查；宣称通过必须附带**实际命令与输出证据**，同一问题连续 **3 轮修复失败强制熔断**，且严格做到 **1 Story = 1 可回滚 Commit**。
5. **上下文卫生与安全红线（防跑偏）**：AI 按阶段加载矩阵只读直接上游文档以防 Context Rot；严禁破坏性 Git 操作，且将来自 Tracker 的外部内容严格隔离为纯数据。
6. **中心化多级 Agent 协作（提质提速不失控）**：宪法只抽象 **Lead（主控）/ Advisor（顾问审计）/ Worker（执行子代理）** 三角色，成员与模型家族声明在 `PROJECT_STATE.md` 中，由 `agent-cast` + 纯标准库辅助脚本 `tools/agile_cast.py` 实现确定性异构路由、主仓冻结任务快照与全批事后越界检测。主干写入、提交与 Tracker 留痕保持**单写者**，并行 Story 在独立 `git worktree` 中隔离执行、串行验收合并。

---

## 二、首次准备（仅需做一次）

### 1. 将本仓库设为 GitHub 模板仓库
1. 打开本仓库的 GitHub 页面 → 点击顶部 **`Settings`**。
2. 在 General 下方勾选 **`Template repository`**。
3. 以后每次开新项目，直接点击仓库首页绿色的 **`Use this template` → `Create a new repository`** 即可一键生成干净的新项目骨架。

### 2. 工具与环境确认（按需准备）
- **AI 编程工具（任选其一，可随时混用）**：
  - **Antigravity / Codex / Cursor**：原生自动识别根目录的 `AGENTS.md`。
  - **Claude Code**：自动识别根目录的 `CLAUDE.md`（内部已指向 `AGENTS.md`）。
- **多 Agent 外部 CLI 协作（推荐，未安装可降级）**：
  - 本机安装 **Python 3.9+**（纯标准库，零第三方依赖，供 `tools/agile_cast.py` 运行）与 [`agent-cast`](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast) 技能；若暂未安装，可在 Stage 0 预授权 `native-subagent` 统一走原生只读 Subagent。
- **外部工具链（仅 L2 / L3 项目按需）**：
  - **UI 视觉设计**：配置 `stitch-mcp`（仅 L3 全栈项目需要）。
  - **项目管理（二选一）**：配置 `mcp-server-tapd`（TAPD 模式），或本机安装并登录 `gh` CLI / GitHub MCP（GitHub 模式）。

---

## 三、新项目快速启动（3 步上手）

### Step 1：创建新项目目录
- **方式 A（推荐）**：在 GitHub 点击 `Use this template` 创建新仓库，然后 `git clone` 到本地。
- **方式 B**：直接把本仓库目录复制到本地新文件夹（删除 `.git` 后重新 `git init`）。

### Step 2：用任意 AI 工具打开新项目
无需任何额外插件或配置，直接打开该项目根目录即可。

### Step 3：发送第一句启动口令（进入 Stage 0）
在对话中输入：
> **“读取 `AGENTS.md` 和 `PROJECT_STATE.md`，按敏捷方法论启动新项目（Stage 0）。”**

AI 会一次性问你 **3 个选择题**：
1. **一句话目标 + 项目分级（选一档）**：
   - **L1 微型原型 / 脚本**（1~3 天）：跳过繁重流程，只写 1 页 `docs/SPEC.md` → 经一般审核它审并确认 1 次 → 编码自测并经一般审核它审（同步完成 Stage 9 极简上线核对）后交付。
   - **L2 无 UI 系统**（后端 API / CLI / 自动化服务）：走完整业务与技术闭环，自动跳过 UI 说明书与 Stitch。
   - **L3 标准全栈业务系统**（带前端界面的完整产品）：走 Stage 0 ~ Stage 9 全流程。
2. **项目管理工具**：选 `TAPD`、`GitHub` 或 `无（仅 L1）`。
3. **多 Agent 成员声明表（+ L3 是否启用 Stitch）**：一次性确认本项目的声明式成员与模型家族表（`lead`、`worker`、`light-review`、`deep-review`、`cross-review`、`fallback`/`arbiter`，写入 `PROJECT_STATE.md` 第 1.1 节后，后续由 `tools/agile_cast.py` 自动路由并校验异构，无需每次手动选模型）。

你回答完这 3 个问题后，AI 会自动填好 `PROJECT_STATE.md` 并把被裁剪的阶段标为 `SKIPPED`，直接带你进入 Stage 1。

---

## 四、逐阶段实战操作手册（Stage 0 ~ Stage 9）

> 💡 **如果你选的是 L1 微型原型**：AI 会通过几轮简短提问直接生成 1 页 `docs/SPEC.md`（目标 / 明确不做 / 核心逻辑 / 技术选型 / AC），经**一般审核**它审后交你确认。你回复 **“定稿，开始写代码”** 后，AI 编码自测并经一般审核它审（含 Stage 9 极简上线核对，免写完整发布文档）后交付，跳过下面 Stage 2~7。

以下是 **L2 / L3 标准项目** 的逐阶段操作指南：

---

### Stage 1｜需求访谈
- **怎么做**：像和资深产品经理聊天一样，用自然语言把想法告诉 AI。AI 会用**苏格拉底提问法**分轮向你追问（每轮 4~6 个关键问题），重点帮你厘清角色、业务主干、硬性约束和**“本期明确不做清单”**。
- **产出物**：`docs/01_requirements.md`
- **你审什么**：Lead 会先自动调用 `PROJECT_STATE.md` 预设的**一般审核**模型按奥卡姆它审清单审查，核实后亮出“建议砍掉的伪需求”。你重点看 **Out of Scope（不做清单）** 是否干净、外部依赖是否都标出来了。
- **放行口令**：`需求采集书定稿，锁版并进入 Stage 2。`

---

### Stage 2｜业务时序图
- **怎么做**：AI 基于定稿的需求采集书，绘制 Mermaid 业务时序图与异常分支表。
- **产出物**：`docs/02_sequence.md`
- **你审什么**：主干流程是否首尾闭环？**失败、拒绝、超时、取消、重试**这些异常分支有没有死胡同？
- **放行口令**：`时序图定稿，锁版并进入 Stage 3。`

---

### Stage 3｜PRD 规格说明书
- **怎么做**：AI 基于时序图生成**面向 AI 可执行的 PRD**（不写虚词，全用状态机表、字段精度表、权限隔离矩阵和可测试 AC）。
- **产出物**：`docs/03_prd.md`（开发期业务规则的**唯一事实来源**）
- **你审什么**：
  1. 每个实体的状态机流转是否严密？
  2. 金额/份额小数位、时区（如 UTC+8）、越权处理是否写死无歧义？
  3. 每条 AC 是否客观可测？
- **放行口令**：
  - L3 项目：`PRD 定稿，锁版并进入 Stage 4。`
  - L2 项目：`PRD 定稿，锁版并跳过 UI 直接进入 Stage 6 技术方案。`

---

### Stage 4｜UI 规划说明书 *(仅 L3)*
- **怎么做**：AI 基于 PRD 规划极简路由、页面布局、交互控件、空态/加载态/错误态与高风险二次确认。
- **产出物**：`docs/04_ui_spec.md`
- **你审什么**：有没有本可以用 Tab/弹窗/抽屉却拆成多余页面的？PRD 的按钮和字段是不是 100% 映射上了？
- **放行口令**：`UI 说明书定稿，锁版。接下来并行推进 Stage 5（Stitch 视觉设计与 HTML 原型）和 Stage 6（技术方案）。` *(也可以先做 5 再做 6)*

---

### Stage 5｜UI 视觉设计与 HTML 演示原型 *(仅 L3；可与 Stage 6 并行)*
- **怎么做**：
  1. AI 基于 `04_ui_spec.md` 调用 `stitch-mcp` 生成核心页面视觉稿，并收敛设计系统到 `docs/DESIGN.md`。
  2. 你确认 Stitch 视觉设计定稿后，AI 基于定稿视觉稿与 `docs/DESIGN.md` 生成 **1 页自包含 HTML 原型**（`ui/prototype.html`），浏览器直接打开即可演示核心界面与交互。
- **产出物**：`ui/`、`docs/DESIGN.md` 与 `ui/prototype.html`（Stitch Project ID 自动记入 `PROJECT_STATE.md`）
- **你审什么**：视觉稿与演示原型有没有被模型顺手塞进 PRD 没要求的假图表、消息红点或多余按钮？核心交互流转能否在单页 HTML 原型中直观演示？
- **放行口令**：
  - Stitch 定稿：`Stitch 设计定稿，请生成 1 页 HTML 演示原型。`
  - 原型确认：`HTML 演示原型确认通过，Stage 5 锁版。`

---

### Stage 6｜轻量技术方案与数据模型 *(可与 Stage 5 并行)*
- **怎么做**：AI 基于 PRD（及 UI 说明书）制定极简技术栈、目录结构、核心数据表（字段类型与精度）、关键 API 契约与环境变量清单。
- **产出物**：`docs/06_tech_spec.md`
- **你审什么**：技术栈够不够轻？金额/核心数值是不是用的 `Decimal/Numeric` 而不是 `Float`？API 和表结构能不能直接支撑开发？
- **放行口令**：`技术方案定稿，锁版并进入 Stage 7。`

---

### Stage 7｜敏捷规划（TAPD / GitHub 双轨）
- **前置动作（你手工做，10 秒）**：
  - **TAPD 模式**：在 TAPD 网页端新建一个空敏捷项目，把项目名称（或 `workspace_id`）发给 AI。
  - **GitHub 模式**：确认好当前 `owner/repo` 仓库名告知 AI。
- **AI 做什么**：基于定稿的 `PRD + UI + Tech Spec`，按 **M0（脚手架+测试底座）→ M1..Mn（垂直业务里程碑）** 拆解 Story/Issue（自带可测试 AC，不拆子 Task、不填工时），直接写入 TAPD 或 GitHub。
- **你审什么**：里程碑先后依赖对不对？单条 Story 大小适不适合 AI 一次独立闭环？外部阻塞标出来了没有？
- **放行口令**：`敏捷计划定稿，锁版并进入 Stage 8 开发。`

---

### Stage 8｜敏捷开发与 Bug 闭环（核心编码阶段）

#### 8.1 日常推 Story（正常自走、异常中断）
你只需发一句：
> **“按敏捷计划执行编码”**（或指定 **“做 TAPD/GitHub 里的 Story #xxx”**）

AI 会全自动完成以下 6 步闭环：
1. **拉取单条 Story** → 检查有无外部阻塞；
2. **开工留痕** → 在 TAPD/GitHub 标记为 `开发中 / in-progress`；
3. **微计划缓冲** → 若改动 >3 个文件，先列 ≤10 行微计划（改哪些文件 + 跑什么命令）；
4. **编码 + 高风险 TDD** → 涉及权限、状态机、精度、安全的代码，先写失败测试（Red）再写实现跑绿（Green）；
5. **候选提交 + 双阶段冷眼审查** → 跑通标准验证后先建本地 `Candidate Commit`（确保 `--diff` 完整覆盖改动），再由 `tools/agile_cast.py prepare-review` 自动路由完成第一关（PRD/AC 合规）与第二关（精度/时区/越权/安全）审查；
6. **提交与留痕** → 执行 **1 Story = 1 独立 Commit（带 Story ID）** → 更新状态为 `测试中/已实现`（或提 PR）→ 自动发表评论（改动文件 + 关键实现 + 逐条 AC 自测结果）。

#### 8.2 里程碑验收与 Bug 修复
- **Milestone 验收**：每跑完一个 Milestone，AI 会汇总交付清单并跑端到端主干自测，由你集中体验验收（避免每条小 Story 打扰你）。
- **哪些缺陷进 TAPD / GitHub Bug 库**：
  - **必须建单跟踪**：所有**人工测试 / 里程碑验收 / 生产环境**发现的逃逸缺陷，以及 AI 自测意外发现的**跨模块存量缺陷**或**阻塞 / 3 次熔断缺陷**（AI 会先查重再建单并回报单号）。
  - **不建单、当场闭环**：当前 Story 提交前，AI 在 TDD/自测/双阶段审查中发现的**本 Story 内部问题**直接当场修复并沉淀为自动化测试，保持 Bug 库高信噪比。
- **修 Bug**：你把发现的问题录到 TAPD Bug 或 GitHub Issue（标签 `bug`），发一句：
  > **“处理 TAPD/GitHub 中的 Bug”**
  
  AI 会按 **Systematic Debugging** 闭环执行：先写失败回归用例复现 → 证据定根因（严禁盲猜）→ 最小范围修复跑全绿（涉及权限/状态机/精度/安全/鉴权与数据连接配置的高风险 Bug 须经 Advisor `review` 审查，二次修改后须重跑回归）→ 关单并评论根因、回归命令输出、审计摘要与 1 句话防复发经验。

---

### Stage 9｜发布就绪与上线核对（Release Gate）
所有目标里程碑验收完成后，发一句：
> **“执行上线前核对（Stage 9）。”**

- **产出物**：`docs/09_release_gate.md`（含上线硬核对单 + Release Notes）
- **你审什么**：生产环境变量/密钥、DB 迁移脚本、生产 Build、主干冒烟结果、5 分钟回滚预案是否全部打勾。
- **放行口令**：`核对通过，准予上线，锁版结项。`
- **可选复盘**：如果这个项目踩了值得记住的坑，顺手在文档末尾记 3~5 条要点，反哺回你的 `ai-agile-kit` 模板库。

---

## 五、多级 Agent 协作机制与 Swarm 化辅助层（V3.1 升级）

依托本机 [`agent-cast`](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast) 技能与本仓库内置的纯标准库辅助脚本 `tools/agile_cast.py`（借鉴 Swarm 的角色自动路由、冻结任务快照与全批守卫思想，**不依赖任何特定宿主独占能力，100% 跨工具通用**），你可以把不同外部 CLI 模型的强项编排进敏捷闭环：

### 1. 三角色职责与声明表示例

| 角色 | 职责与边界 | 声明表示例（填在 `PROJECT_STATE.md` 第 1.1 节，行序即同级顺位） |
| :--- | :--- | :--- |
| **Lead（主控）** | 唯一对接你；默认专注**调度与把关**——借助 `tools/agile_cast.py` 完成并行准入、冻结任务生成、全批事后越界检测、确定性路由审查与安全回收，同步最新主干后亲自复跑验证与串行合并 | `antigravity`（`google` / `gemini-4-neon` / `lead`） |
| **Worker（常规执行）** | 承担边界清晰的常规编码、单测与结构化长文档草稿；编码类在独立 `git worktree` 中由 Lead 宿主后台并发拉起，文档类经 `prepare-draft` 走只读 `ask` 通道仅输出草稿 | `dsh`（`deepseek` / `deepseek-reasoner` / `worker`） |
| **Advisor（顾问审计）** | 只读参与，由 `prepare-review` 按 `PROJECT_STATE.md` 声明表自动完成**跨家族优先 + 同级行序**路由与 `--diff` 防漏审校验，支持 `--skip-member` 跳过冷却成员、支持 Stage 6 `plan` 场景，第 3 轮仲裁直接核验 `PROJECT_STATE.md` 用户授权记录 | 一般审核 `sol`；重要节点/跨家族双审 `astra` + `opus`；兜底/仲裁 `carbon` |

### 2. `tools/agile_cast.py` 六大子命令速查

| 子命令 | 一句话作用 | 解决的痛点 |
| :--- | :--- | :--- |
| `preflight` | 并行准入硬校验（L2/L3、上游 `LOCKED`、白名单零交集、敏感环境变量拦截） | 防脏环境与文件冲突 |
| `prepare-work` | 批量建 `git worktree`、可选冻结装依赖、生成冻结任务并打印 `--baseline-digest` | 一键并行开箱，告别手工建目录 |
| `prepare-draft` | Stage 1~6 结构化文档草稿只读派工（走 `cast.py run ask`，不建 worktree） | 长文档外包同时严防误改 `docs/` |
| `verify-guard` | 全批一次性事后越界检测（主仓/`.git` 指纹 + 基于 Git 对象的白名单核验） | 兜底无沙箱外部 CLI 的越界修改 |
| `prepare-review` | 按 5.1 矩阵自动路由异构模型 + 强制 `--diff` 干净校验 + 生成冻结审查任务 | 消除选模焦虑与未提交改动漏审 |
| `cleanup` | 先验主干合入证明（含 Squash Merge `--merged-head`）或 `--discard-aborted`，再回收 | 防止误删未合入或新提交分支 |

> 💡 **离线自测与防误收集提示**：`tools/agile_cast.py` 只认 `PROJECT_STATE.md` 声明表中的模型家族与底层模型说明（自动剥离 `-low/-medium/-high/-xhigh/-max/-none` 深度后缀），零猜测、防伪异构。模板维护者可通过 `python -m unittest tools/verify_agile_cast.py -v` 一键跑通全量离线测试（零网络与 LLM 额度消耗，且命名避开 `pytest` 默认收集规则）。

**触发时机与并行协议**：
- 完整的按风险分级审计矩阵（L1 单线程 vs L2/L3 必审节点）与 Stage 8 `git worktree` 并行隔离合并流程，以 [`WORKFLOW.md` 第五节](./WORKFLOW.md#五-多级-agent-协作协议lead--advisor--worker) 为唯一事实来源，本说明书不重复列举以防漂移。

---

## 六、高频口令速查表（直接复制）

| 场景 | 直接复制发送给 AI |
| :--- | :--- |
| **新项目开局** | `读取 AGENTS.md 和 PROJECT_STATE.md，按敏捷方法论启动新项目（Stage 0）。` |
| **新对话 / 换工具续接** | `读取 AGENTS.md 和 PROJECT_STATE.md，汇报当前进度并继续推进。` |
| **触发阶段它审** | `请用 agile_cast.py prepare-review 按 PROJECT_STATE.md 声明表执行 WORKFLOW.md 当前阶段门禁清单，核实后列出疑点和可砍项。` |
| **拍板定稿过关** | `当前阶段定稿通过，请将 PROJECT_STATE.md 标记为 LOCKED，并进入下一阶段。` |
| **自动拉 Story 编码** | `按敏捷计划执行编码，拉取下一条未完成的 Story 完成闭环。` |
| **并行推多条 Story** | `按 WORKFLOW.md 第五节用 agile_cast.py 检查当前 Milestone 可并行的 Story，批量建 worktree 并行派工给 Worker，全批过 verify-guard 后逐条验收合并。` |
| **指定顾问审计** | `让 Advisor 审一下当前方案 / 这条 Story 的改动，核实后把问题与回应表发我。` |
| **指定某条 Story** | `按敏捷计划执行编码，本次做 Story #<ID>。` |
| **系统化修 Bug** | `拉取当前未关闭的 Bug，按 Stage 8.2 系统化排错闭环修复并留痕。` |
| **开发期临时改需求** | `这个地方需要调整：[描述变化]。请先判断属于小改还是大改，按 AGENTS.md 的 Spec 变更协议同步文档后再改代码。` |
| **发起上线前核对** | `所有里程碑已验收，请执行 Stage 9 上线前核对并生成 docs/09_release_gate.md。` |

---

## 七、实战 FAQ 与避坑指南

### Q1：中途换了电脑，或者从 Antigravity 切换到了 Claude Code / Cursor，会断片吗？
**不会。** 因为全部上下文真相都固化在仓库的 `PROJECT_STATE.md` 和已 `LOCKED` 的 `docs/` 文档里。在任何新工具里打开仓库，只需发一句 `读取 AGENTS.md 和 PROJECT_STATE.md，继续当前阶段`，AI 10 秒内就能精准接管。

### Q2：AI 突然“热心肠”抢跑，我还没定稿它就开始写下一阶段文档或写代码怎么办？
直接打断它并回复：
> `触发防偷跑硬锁：当前阶段尚未 LOCKED，请撤回越界产物，先完成本阶段门禁它审等我定稿。`

### Q3：写代码写到一半，发现 PRD 漏了一个字段或者想改业务流程怎么办？
- **小改动**（补字段校验、改提示文案、不改业务边界）：告诉 AI 先改 `docs/03_prd.md`（或 `06_tech_spec.md`）并在 `PROJECT_STATE.md` 变更日志记一行，再改代码。
- **大改动**（改核心状态机、增减角色权限、改核心主表）：停下当前 Story，先确认新的 Spec 再同步更新 TAPD/GitHub 和代码，严禁代码和文档“两张皮”。

### Q4：某条 Story 拆得太大，AI 改了十几个文件开始写乱了怎么办？
利用 **1 Story = 1 Commit** 的保护伞，直接让 AI `git checkout` / 回退到上一个干净 Commit，把这条大 Story 在 TAPD/GitHub 中拆成 2 条更清晰的 Story，再逐条重做。

### Q5：某个外部 CLI 限流/冷却了，或者中途切换了主控 AI 工具怎么办？
- **限流 / 冷却切换**：在调用 `tools/agile_cast.py prepare-work` / `prepare-review` 时加上 `--skip-member <冷却成员名>`，脚本会自动按 `PROJECT_STATE.md` 已授权顺位切换至下一合法异构候选，无需改动配置表。
- **切换主控工具**：只需在调用时传入 `--me <当前宿主成员名>`（确保该成员已在 `PROJECT_STATE.md` 声明表中），即可无缝接管。

### Q6：怎么把新项目里总结的好经验反哺到 `ai-agile-kit`？
每个项目结项时，挑出 1~3 条**对未来所有项目都通用的铁律或检查项**，加到本仓库的 `WORKFLOW.md` 或对应模板里（注意：只加通用规则，严禁把某个具体行业的业务细节污染进通用模板库）。

---

## 八、模板库文件职责总览

```text
ai-agile-kit/
├── README.md                 # 本使用说明书（给人类看，AI 日常执行无需加载）
├── AGENTS.md                 # 核心宪法：奥卡姆剃刀、极简闭环、防偷跑硬锁、SSOT 变更协议
├── CLAUDE.md                 # Claude Code 极简入口（指向 AGENTS.md）
├── PROJECT_STATE.md          # 跨会话/跨 AI 状态中枢（分级、声明式成员表、LOCKED 门禁、实时进度）
├── WORKFLOW.md               # Stage 0~9 完整 SOP + 分级裁剪 + 内置它审清单 + TAPD/GitHub 双轨手册
├── tools/                    # V3.1 纯标准库多 Agent 辅助层（日常按命令调用，勿将源码读入业务上下文）
│   ├── agile_cast.py         # 6 子命令辅助脚本（preflight/prepare-work/prepare-draft/verify-guard/prepare-review/cleanup）
│   └── verify_agile_cast.py  # 离线 unittest 测试集（命名为 verify_*.py 避开用户项目 pytest 自动收集）
└── templates/                # 8 份面向 AI 可执行的精炼模板（新项目实际产物统一输出到 docs/）
    ├── 00_spec_l1.md         # L1 极简规格模板（1 页合并需求与技术，跳过 Stage 2~7）
    ├── 01_requirements.md    # 业务需求采集书模板（含 Out of Scope 清单）
    ├── 02_sequence.md        # 业务时序图模板（Mermaid 主干 + 异常分支表）
    ├── 03_prd.md             # PRD 规格模板（状态机、数值精度、权限矩阵、可测试 AC）
    ├── 04_ui_spec.md         # UI 规划模板（极简路由、交互态、空/错态、二次确认）
    ├── 06_tech_spec.md       # 轻量技术方案与数据模型模板（栈、表结构、API 契约、标准验证命令）
    ├── 09_release_gate.md    # 上线前硬核对单与 Release Notes 模板
    └── 10_task_brief.md      # 冻结任务快照模板（对齐 agent-cast 与 agile_cast.py）
```

---

## 九、版权与开源协议

- **版权所有**：Copyright © 2026 [mouxmouxmoux](https://github.com/mouxmouxmoux/ai-agile-kit)
- **开源协议**：本项目基于 [MIT License](./LICENSE) 开源。您可以自由地使用、复制、修改、合并、发布、分发、再授权或销售本项目的副本，仅需在所有副本或重要部分中保留上述版权声明与本许可声明。
