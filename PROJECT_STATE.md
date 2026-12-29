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
| **默认模型与审核绑定** | `待确认（Stage 0 填写）` | Stage 0 与用户一次性确认并写入本表后，后续全流程直接按配置执行，无需每次显式指定（填写本机 `agent-cast` 成员名并注明底层模型与通道，本地 CLI 与跨家族组合优先；未装 `agent-cast` 可在 Stage 0 预授权填 `native-subagent` 统一走原生只读 Subagent，无需逐点询问；以下示例仅供参考，未确认前不自动外发）：<br>• **Lead（主控调度）**：`待填` *(默认专注沟通/调度/验证/交付，未配 Worker 时兜底执行；供 `--me` 使用；示例：`antigravity(neon)`)*<br>• **一般审核（默认它审）**：`待填` *(承担普通阶段门禁 Stage 1.2/2.2/4.2/5.2、L1 门禁、低/普通风险 Story 及第一关 Spec 审查；底层模型须与执行者不同且优先跨家族；示例：`sol(gpt-6.2-sol CLI)`)*<br>• **重要节点审核（第 1 轮）**：`待填` *(承担 L2/L3 重要节点门禁 Stage 3.2/6.2/7.3/9.2、高风险 Story/Bug 与里程碑审计；示例：`astra(gpt-6.3-astra CLI)`)*<br>• **异构双重审核（第 2 轮）**：`待填` *(底层模型须与第 1 轮及执行者不同且优先跨家族；示例：`opus(claude-opus-5-5 CLI)`)*<br>• **自动补位 / 第 3 轮仲裁**：`待填` *(成员不可用时的已授权自动补位顺位；第 3 轮仲裁每次单独询问用户；示例：`carbon(gemini-4-carbon)`)*<br>• **Worker（常规执行）**：`待填 / N/A` *(默认承担边界清晰的编码与结构化文档草稿，与审核成员跨家族错开；示例：`dsh(deepseek)`)* |
| **并行与审计策略** | `并发上限: 2 \| 审计: 按风险分级` | L1 填 `单线程 / 默认一般审核（重要节点按需）`；L2/L3 见 `WORKFLOW.md` 第五节 |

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
- **未决高级分歧（待用户裁决）**：`无` *(格式：`<节点/Story> | 分歧摘要 | 已参与轮次与成员 | 用户选择：直接裁决 / 启用第3轮(<成员>)`)*

| Story / Issue | 风险等级 | 执行者（Lead/Worker） | 分支 / Worktree | 任务基线 SHA | 失败对象与轮次 | 状态 | 阻塞 / 交付进度 / 备注 |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| `无` | - | - | - | - | `无` *(格式：`<项>: <轮次>/3`)* | - | - |

> **对账规则**：外部 Tracker 与本表不一致时，以**已落地 Git 提交历史 + Tracker 真实状态**为准先核对再续接，防止交付中途失败后重复提交或重复建 PR。

---

## 4. Spec 变更日志（开发期回流记录）

| 日期 | 涉及权威文档 | 变更摘要 | 是否经用户确认 |
| :--- | :--- | :--- | :--- |
| - | - | - | - |
