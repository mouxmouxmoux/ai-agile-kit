# 项目状态中枢（PROJECT_STATE.md）

> **跨会话/跨 AI 唯一进度真相**。每次进入新阶段、完成定稿（`LOCKED`）或切换当前 Story/Bug 时，AI 必须同步更新本文件。

---

## 1. 项目基础配置（Stage 0 初始化）

| 配置项 | 当前值 | 说明 |
| :--- | :--- | :--- |
| **项目名称** | `待填写` | 一句话项目名称 |
| **项目分级** | `待定级 (L1 / L2 / L3)` | L1 微型原型 / L2 无UI系统 / L3 全栈业务系统 |
| **当前所处阶段** | `Stage 0` | 如 `Stage 1`、`Stage 5 & Stage 6`（并行）、`Stage 8 (M1)` |
| **项目管理工具 (Tracker)** | `待选择 (tapd / github / none)` | TAPD 走 MCP；GitHub 走 `gh` CLI 或 MCP |
| **Tracker 项目标识** | `待填写` | TAPD 填 `workspace_id`；GitHub 填 `owner/repo` |
| **UI 设计工具** | `待选择 (stitch / none)` | L3 默认 `stitch`；L1/L2 填 `none` |
| **Stitch Project ID** | `待填写 / N/A` | 关联的 Stitch 项目 ID |
| **标准验证命令** | `待填写` | Stage 6 / M0 锁定（如 `npm test && npm run build`），Stage 8 必跑 |
| **并行与审计策略** | `并发上限: 2 \| 审计: 按风险分级` | L1 填 `单线程 / 默认一般审核（重要节点按需）`；L2/L3 见 `WORKFLOW.md` 第五节 |

### 1.1 多 Agent 成员声明表（Stage 0 确认；表格行序为同级顺位）

> Stage 0 与用户一次性确认并填写下表后，后续全流程由 `tools/agile_cast.py` 自动按“级别 / 阶段 / 风险 / 关卡 / 轮次”查表校验异构与授权，无需每次手动指定模型（**下表为默认示意，Stage 0 须按本机实际 `agent-cast` 成员与模型确认后再启用**；未装 `agent-cast` 可在 Stage 0 预授权 `native-subagent` 统一走原生只读 Subagent）。

| 成员名 | 模型家族 | 底层模型说明 | 授权用途（逗号分隔） |
| :--- | :--- | :--- | :--- |
| `antigravity` | `google` | `gemini-4-neon` | `lead` |
| `dsh` | `deepseek` | `deepseek-reasoner` | `worker` |
| `sol` | `openai` | `gpt-6.2-sol` | `worker, light-review` |
| `astra` | `openai` | `gpt-6.3-astra` | `deep-review, cross-review` |
| `opus` | `anthropic` | `claude-opus-5-5` | `deep-review, cross-review` |
| `carbon` | `google` | `gemini-4-carbon-high` | `fallback, arbiter` |

---

## 2. 阶段门禁状态表

状态枚举：`PENDING`（未开始）｜`IN_PROGRESS`（编写中）｜`IN_REVIEW`（待用户定稿）｜`LOCKED`（用户已定稿冻结）｜`SKIPPED`（按分级裁剪跳过）

| 阶段 | 阶段名称 | 状态 | 定稿产物路径 | 定稿日期 |
| :--- | :--- | :--- | :--- | :--- |
| Stage 0 | 项目启动与定级 | `PENDING` | `PROJECT_STATE.md` | - |
| Stage 1 | 需求访谈 | `PENDING` | `docs/01_requirements.md` *(L1 为 `docs/SPEC.md`)* | - |
| Stage 2 | 业务时序图 | `PENDING` | `docs/02_sequence.md` | - |
| Stage 3 | PRD 规格说明书 | `PENDING` | `docs/03_prd.md` | - |
| Stage 4 | UI 规划说明书 | `PENDING` | `docs/04_ui_spec.md` | - |
| Stage 5 | UI 视觉设计与 HTML 原型 | `PENDING` | `ui/`、`docs/DESIGN.md` & `ui/prototype.html` | - |
| Stage 6 | 技术方案与数据模型 | `PENDING` | `docs/06_tech_spec.md` *(L1 为 `SKIPPED`，已并入 `docs/SPEC.md`)* | - |
| Stage 7 | 敏捷规划 | `PENDING` | TAPD / GitHub Milestones & Stories | - |
| Stage 8 | 敏捷开发与 Bug 闭环 | `PENDING` | 代码仓库 + Tracker 状态 | - |
| Stage 9 | 上线核对（Release Gate） | `PENDING` | `docs/09_release_gate.md` *(L1 免写，极简验收留痕)* | - |

---

## 3. 开发期实时进度（Stage 8 使用，单线程/并行通用）

- **当前 Milestone**：`待开始`（基线 Commit SHA：`待记录`，供里程碑审查 `--diff` 使用）
- **未决高级分歧（待用户裁决）**：`无` *(格式：`<规范键名，如 stage-3 / story-101 / bug-12 / milestone-M1> | 分歧摘要 | 已参与轮次与成员 | 用户选择：直接裁决 / 启用第3轮(<成员>)`)*

| Story / Issue | 风险等级 | 执行者（Lead/Worker） | 分支 / Worktree | 任务基线 SHA | 失败对象与轮次 | 状态 | 阻塞 / 交付进度 / 备注 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| `无` | - | - | - | - | `无` *(格式：`<项>: <轮次>/3`)* | - | - |

> **对账规则**：外部 Tracker 与本表不一致时，以**已落地 Git 提交历史 + Tracker 真实状态**为准先核对再续接，防止交付中途失败后重复提交或重复建 PR。

---

## 4. Spec 变更日志（开发期回流记录）

| 日期 | 涉及权威文档 | 变更摘要 | 是否经用户确认 |
| :--- | :--- | :--- | :--- |
| - | - | - | - |
