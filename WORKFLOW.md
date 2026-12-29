# AI-Agile 全流程规范与门禁清单（WORKFLOW.md）

本手册定义 **Stage 0 ~ Stage 9** 的执行标准、分级裁剪矩阵、每个阶段的强制自审清单（`x.2` Gate）以及 TAPD / GitHub 双轨操作规范。

---

## 一、 分级裁剪矩阵（Stage 0 定级）

| 阶段 | **L1 微型原型/脚本**（1-3天） | **L2 无 UI 系统**（后端/API/CLI） | **L3 全栈业务系统** |
| :--- | :---: | :---: | :---: |
| Stage 0 启动定级 | ✅ | ✅ | ✅ |
| Stage 1 需求访谈 | 合并为 1 页 `docs/SPEC.md` | ✅ | ✅ |
| Stage 2 业务时序图 | ⏭️ `SKIPPED` | ✅ | ✅ |
| Stage 3 PRD 规格说明书 | ⏭️ `SKIPPED` | ✅ | ✅ |
| Stage 4 UI 规划说明书 | ⏭️ `SKIPPED` | ⏭️ `SKIPPED` | ✅ |
| Stage 5 UI 视觉设计与 HTML 原型 | ⏭️ `SKIPPED` | ⏭️ `SKIPPED` | ✅ |
| Stage 6 技术方案与数据模型 | ⏭️ `SKIPPED` *(并入 `docs/SPEC.md`)* | ✅ | ✅ |
| Stage 7 敏捷规划（TAPD/GitHub） | ⏭️ `SKIPPED` | ✅ | ✅ |
| Stage 8 敏捷开发与 Bug 闭环 | ✅（轻量自测） | ✅ | ✅ |
| Stage 9 上线核对（Release Gate） | ✅（极简验收） | ✅ | ✅ |

> **L1 极简通道**：不维护多份文档、不建 Tracker。按 `templates/00_spec_l1.md` 产出 1 份半页到一页的 `docs/SPEC.md` → 用户确认 1 次（`LOCKED`，Stage 2~7 均标为 `SKIPPED`）→ 直接编码自测并验证交付。

---

## 二、 上下文按阶段加载矩阵（防 Context Rot）

> AI 在每个阶段**只读取下表“必读输入”**，严禁顺手加载 `README.md` 或跨级历史文档：

| 当前阶段 | 必读输入（除此之外不加载） | 本阶段模板 |
| :--- | :--- | :--- |
| **Stage 0** | `AGENTS.md` + `PROJECT_STATE.md` | 无 |
| **Stage 1** | `PROJECT_STATE.md` + 用户输入 | `templates/01_requirements.md` *(L1 用 `00_spec_l1.md`)* |
| **Stage 2** | `PROJECT_STATE.md` + `docs/01_requirements.md` | `templates/02_sequence.md` |
| **Stage 3** | `PROJECT_STATE.md` + `docs/02_sequence.md`（按需查 `01` 边界） | `templates/03_prd.md` |
| **Stage 4** | `PROJECT_STATE.md` + `docs/03_prd.md` | `templates/04_ui_spec.md` |
| **Stage 5 / 6** | `PROJECT_STATE.md` + `docs/03_prd.md` + `docs/04_ui_spec.md` *(L2 无 04)* | `templates/06_tech_spec.md` *(Stage 6)* |
| **Stage 7** | `PROJECT_STATE.md` + `docs/03_prd.md` + `docs/04_ui_spec.md` + `docs/06_tech_spec.md` | 无 |
| **Stage 8** | `PROJECT_STATE.md` + 当前 Story/Bug + 权威文档（`03/04/06/DESIGN`）**相关章节** *(L1 仅读 `docs/SPEC.md`；里程碑审查按基线 diff 审查)* | `templates/10_task_brief.md` *(派工/审计按需)* |
| **Stage 9** | `PROJECT_STATE.md` + `docs/03_prd.md` + `docs/06_tech_spec.md` *(L1 仅读 `docs/SPEC.md`)* + 测试/构建输出 | `templates/09_release_gate.md` |

> **审计交接单例外**：在 Stage 3 / 6 / 7 / 8 / 9 触发 Advisor 审计时，均允许按需加载 `templates/10_task_brief.md`。

---

## 三、 分阶段 SOP 与内置门禁清单

> **通用门禁规则（反橡皮图章）**：每个 `x.2` 环节，AI 必须逐项执行自审清单，并按固定三段式向用户汇报：**① 通过项（附文档定位）② 主动挑刺/建议删减项（必须至少审视 1 个潜在过度设计、模糊口径或边界漏洞）③ 未决风险**。迭代修正至用户明确回复 **“定稿/通过”** 后，将 `PROJECT_STATE.md` 中该阶段标为 `LOCKED`，方可进入下一阶段。

---

### Stage 0｜项目启动与定级（轻量握手）
1. **AI 向用户提出 3 个启动问题**（一次问清）：
   - 本项目的一句话目标是什么？属于 **L1（微型原型）/ L2（无UI后端/脚本）/ L3（全栈业务系统）** 哪一档？
   - 项目管理工具选 **TAPD**、**GitHub** 还是 **无需（L1）**？
   - （若为 L3）UI 视觉设计是否启用 **Stitch MCP**？（若为 L2/L3 且启用多 Agent）确认本机 `agent-cast` 角色成员与底层实际模型、**Advisor 异构双审顺位（本地 CLI 成员优先）及允许自动补位切换的已授权顺位/兜底模型**（第 3 轮仲裁始终每次单独询问，写入 `PROJECT_STATE.md` 前不默认预填授权）。
2. **产出**：更新 `PROJECT_STATE.md` 基础配置，把被裁剪的阶段标为 `SKIPPED`，将 Stage 0 标为 `LOCKED`，自动进入 Stage 1。

---

### Stage 1｜需求访谈
- **1.1 执行**：以**苏格拉底提问法**分轮向用户采集关键信息（目标用户/角色、核心痛点、最小闭环路径、外部依赖、合规/精度底线、**明确不做清单**）。每轮聚焦 4~6 个核心问题，不一次轰炸。信息收齐后按 `templates/01_requirements.md` 生成 `docs/01_requirements.md` *(L1 按 `templates/00_spec_l1.md` 生成 `docs/SPEC.md`)*。
- **1.2 强制自审清单（奥卡姆剃刀门禁）**：
  - [ ] 是否存在无明确输入、无明确状态或无明确结果的“虚需求”？若有，建议砍掉或移至线下。
  - [ ] 是否明确列出了 **Out of Scope（本期明确不做清单）**，防止后期蔓延？
  - [ ] 是否混入了隐性越界功能（如非必要的站内信/消息中心、多级内部审批、复杂看板）？
  - [ ] 关键外部依赖（第三方 API、账号、合规要求）是否已全部标红？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 2｜业务时序图
- **2.1 执行**：基于定稿的 `01_requirements.md`，按 `templates/02_sequence.md` 生成 `docs/02_sequence.md`（优先用 Mermaid `sequenceDiagram` 表达，必要时导出图示）。只写角色交互、状态触发与异常分支，不重复抄写需求背景。
- **2.2 强制自审清单（流程闭环门禁）**：
  - [ ] 所有参与角色与系统边界是否清晰，无“职责模糊的中间层”？
  - [ ] 核心主干流程是否首尾闭环（从发起到终态）？
  - [ ] 关键异常分支（失败、拒绝、超时、取消、重试）是否都有明确去向，无死胡同？
  - [ ] 是否与 `01_requirements.md` 的范围完全一致，未私自新增角色或流程？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 3｜PRD 规格说明书
- **3.1 执行**：基于定稿的 `02_sequence.md`，按 `templates/03_prd.md` 生成 `docs/03_prd.md`。**面向 AI 可执行编写**：用结构化表格定义状态机、字段精度、权限矩阵与可测试 AC，拒绝散文式空话。
- **3.2 强制自审清单（可执行规格门禁）**：
  - [ ] *(L2/L3 必做)* 已调用 Advisor（`check`）对 `03_prd.md` 独立审查，并将核实后的发现与回应表并入本次“主动挑刺”汇报（若触发降级须注明）。
  - [ ] 每个核心实体的**状态机**是否完整（初始态、流转动作、前置条件、合法终态）？
  - [ ] 关键字段的数据类型、**数值精度**（如金额 2 位 / 份额 4 位）、**时区标准**与校验规则是否无歧义？
  - [ ] **权限隔离红线**（谁能看、谁能改、未授权如何处理）是否逐项明确？
  - [ ] 每项功能是否都具备**可自动化/可客观验证的 AC**（无“美观、流畅、友好”等主观描述）？
  - [ ] 是否严守奥卡姆剃刀，未超出时序图范围？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 4｜UI 规划说明书 *(仅 L3)*
- **4.1 执行**：基于定稿的 `03_prd.md`，按 `templates/04_ui_spec.md` 生成 `docs/04_ui_spec.md`。定义极简路由、页面布局、交互控件、空态/加载态/错态及高风险二次确认。
- **4.2 强制自审清单（PRD-UI 交叉一致性门禁）**：
  - [ ] 是否存在本可用 Tab/弹窗/抽屉承接却被拆成多余独立路由的页面？
  - [ ] PRD 中的每一个核心动作、字段展示、状态标签和权限限制，在 UI 中是否都有 100% 映射（无遗漏、无多加）？
  - [ ] 空态、错误态、加载态以及**高风险操作的二次确认**是否全部覆盖？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 5｜UI 视觉设计与 HTML 演示原型 *(仅 L3；可与 Stage 6 并行)*
- **5.1 执行（Stitch 视觉设计）**：基于定稿的 `04_ui_spec.md`，调用 `stitch-mcp` 创建/设计核心页面，提取并沉淀设计系统 `docs/DESIGN.md` 与页面产物至 `ui/`，并把 Stitch Project ID 写入 `PROJECT_STATE.md`。
- **5.2 强制自审清单（视觉与交互还原门禁）**：
  - [ ] `04_ui_spec.md` 列出的核心页面与关键状态是否均已出图？
  - [ ] 视觉稿中是否被模型顺手塞入了 PRD 未要求的装饰性图表、假通知铃铛或多余按钮？（若有，清理或标注忽略）
  - [ ] 设计 Token（配色、字体、圆角、间距）是否已收敛至 `DESIGN.md`？
  - [ ] 用户已回复确认 Stitch 视觉设计定稿。
- **5.3 生成 1 页 HTML 演示原型（Stitch 定稿后）**：
  - 在用户确认 Stitch 设计定稿后，基于定稿的 Stitch 视觉稿、`docs/DESIGN.md` 与 `docs/04_ui_spec.md`，生成 **1 页自包含 HTML 原型**（输出至 `ui/prototype.html`），供浏览器直接打开演示核心页面与关键交互流转（纯演示原型，使用 Mock 数据、无构建依赖，不作为生产代码，且严禁塞入 PRD 未定义的功能）。
  - 演示原型经用户确认通过 → 更新 `PROJECT_STATE.md` 中 Stage 5 为 `LOCKED`。

---

### Stage 6｜轻量技术方案与数据模型 *(可与 Stage 5 并行)*
- **6.1 执行**：基于定稿的 `03_prd.md`（及 `04_ui_spec.md`），按 `templates/06_tech_spec.md` 生成 `docs/06_tech_spec.md`。锁定技术栈、项目目录结构、核心表结构/ER、关键 API 契约及安全/精度实现方案。
- **6.2 强制自审清单（极简架构门禁）**：
  - [ ] *(L2/L3 必做)* 已调用 Advisor（`check` 审查当前方案；若架构选型分歧大，可先用 `plan` 独立出方案再对照）对 `06_tech_spec.md` 独立审查，并将核实后的发现与回应表并入本次“主动挑刺”汇报（若触发降级须注明）。
  - [ ] 技术栈是否够轻、够成熟，未引入非必要的微服务、消息队列或重型中间件？
  - [ ] 数据模型是否严格支撑 PRD 的所有状态机、数值精度（如 Decimal 而非 Float）与审计留痕字段？
  - [ ] 核心 API 契约（路径、入参、出参、权限校验、错误码）是否能直接支撑前后端联调？
  - [ ] 外部依赖、环境变量、敏感密钥管理及**标准验证命令**（可同步至 `PROJECT_STATE.md`）是否已清晰列出？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 7｜敏捷规划（TAPD / GitHub 双轨）
- **7.1 前置准备**：用户手工在 TAPD 新建敏捷项目（或新建 GitHub 仓库），将项目名称 / `workspace_id` / `owner/repo` 告知 AI，AI 写入 `PROJECT_STATE.md`。
- **7.2 执行**：基于定稿的 `PRD + UI（仅 L3）+ Tech Spec`，按 **AI 编程模式**拆解里程碑与 Story，并调用对应工具（见第四节双轨手册）写入：
  - **M0（脚手架与基础设施）**：项目初始化、DB 迁移、鉴权底座、基础布局。
  - **M1 → Mn（业务里程碑）**：按端到端垂直业务切片组织，每条 Story 必须附带清晰的 **背景引用 + 可测试 AC**。
- **7.3 强制自审清单（可执行规划门禁）**：
  - [ ] *(L2/L3 必做)* 已调用 Advisor（`check`）对里程碑依赖与 Story 粒度独立审查，并将核实后的发现并入本次“主动挑刺”汇报（若触发降级须注明）。
  - [ ] Milestone 依赖顺序是否合理（M0 在先，上游实体在下游业务之前）？
  - [ ] 单条 Story 粒度是否适合 **1 次独立 AI 编码闭环**（不过大导致失控，不过碎导致反复改同一文件）？
  - [ ] 是否严格遵守极简原则（**不拆细碎子 Task，不填工时**）？
  - [ ] 每条 Story 的 AC 是否均可客观自测，且外部阻塞依赖已标出？
  - [ ] 用户已回复确认定稿 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。

---

### Stage 8｜敏捷开发与 Bug 闭环（融合 Superpowers 编码纪律）

#### 8.1 Story 开发闭环（1 Story = 1 闭环）
1. **拉取**：按 `M0 → Mn` 顺序拉取目标或下一条未完成的 Story/Issue，读取完整描述与 AC；若存在外部阻塞立即暂停告知用户。**进入新 Milestone 的第一条 Story 开工前**，先切回主干并同步远程（有远程时 `git fetch && git pull --ff-only`），确认仓库已有初始提交且已 `LOCKED` 的规格文档已提交（**GitHub 模式须先将规格提交合入远程主干**——无保护直接推送，有分支保护则走 PR 合入，避免后续 Squash Merge 分叉），再把当前已与远程对齐的主干 `HEAD` 记为 `PROJECT_STATE.md` 的**里程碑基线 Commit SHA**。
2. **开工留痕**：将 Tracker 状态更新为 `开发中 / in-progress`，同步更新 `PROJECT_STATE.md`。
3. **微计划缓冲（仅复杂 Story）**：若预计改动 **超过 3 个文件**，动手前先在回复中输出极简微计划（不超过 10 行：涉及的文件路径 + 核心逻辑点 + 自动化验证命令），防中途失焦。
4. **编码与 TDD（Red-Green）+ 证据优先**：
   - 严格按 AC 与 `PRD / UI / Tech Spec` 编码，严禁越界加功能或顺手大重构。
   - **高风险逻辑强制 TDD**：凡涉及**权限隔离、状态机流转、金额/份额/数值精度、核心安全校验**的代码，必须先编写会失败的测试用例（Red），确认失败并保留失败输出后再编写业务实现跑绿（Green），严禁写完代码凑假测试或弱化断言迁就错误实现。（M0 脚手架须率先配好测试运行器并把验证命令写入 `PROJECT_STATE.md`；纯 UI 布局/样式微调免写单测，以 Build 通过与视觉核对为准。）
   - **3 次失败熔断**：同一测试或构建连续修复 **3 轮仍未通过**时，立即停止盲目试错，向用户汇报“已验证假设 + 原始报错日志 + 2 个候选方向”（若发现历史模块存量缺陷或触发 3 次熔断，按 8.2 边界先建 Bug 单留痕）。
   - 若遇小范围 Spec 补充，先更新对应文档并记录 `PROJECT_STATE.md` 变更日志，再改代码；若遇大范围流程/架构变更，暂停问用户。
5. **双阶段冷眼审查（Two-Stage Review）**：在候选代码上跑通 `PROJECT_STATE.md` 中的标准验证命令且全绿后、合入主干/更新 Tracker 状态前，必须按固定顺序完成两道关卡审查（分级口径统一：**高 = Blocker、中 = Major、低 = Minor（仅供参考，不阻断交付）**）：
   - **第一关（Spec 合规审查）**：逐条对照 PRD 与 Story AC，检查是否 100% 满足、有无漏项、有无越界多加功能（由 Lead 或原生独立 Subagent 只读执行）。
   - **第二关（代码质量与安全审查）**：检查数值精度类型（严禁 Float 存金额）、时区统一、越权与空值边界、配置/鉴权/数据连接安全、无硬编码密钥。按第五节风险分级矩阵决定是否由 Advisor（`review`）执行；**若审查后修改了代码，必须重新跑通标准验证命令，确保最终提交与交付证据对应同一份代码**。
6. **提交与交付留痕**：双检通过且最终验证全绿后，由 **Lead** 按 Tracker 模式形成 **1 Story = 1 独立可回滚提交**（Commit 注明 Story/Issue ID，如 `feat(story-101): ...`）：
   - **TAPD 模式**：合入主分支形成单次提交，更新 Story 状态为 `测试中 / 已实现` 并发表评论；
   - **GitHub 模式**：推送 `feat/issue-<id>` 分支提 PR（正文 `Closes #<id>`，采用 Squash Merge 保证默认分支仅留 1 个提交）并发表评论；无分支保护且获授权时由 Lead 合入，有分支保护则待用户合入（建议开启“合入前要求分支与主干同步”；**已推送的 PR 若落后主干，采用 `git merge` 或 GitHub `Update branch` 同步，严禁 rebase 后 `git push --force`**）。**PR 合入后必须切回主干执行 `git fetch && git pull --ff-only` 同步远程主干；若发现等待期间有其他提交先合入，Lead 须在最新主干重跑一次标准验证命令（失败则按 8.2 建 Bug 单）**。
   - **评论固定包含**：**① 改动文件清单 ② 关键实现摘要 ③ 逐条 AC 自测结果与真实命令输出摘要 ④ 审计摘要（若有 Advisor 参与或降级）**。若交付中途工具报错（如已 Commit 但 Tracker 更新失败），立即暂停并在 `PROJECT_STATE.md` 记录已完成步骤，恢复时先查 Git 与 Tracker 真实状态防重复提交/建 PR。每完成 1~2 条复杂 Story 后，建议提示用户新开会话或压缩上下文以防污染。

#### 8.2 里程碑验收与系统化 Bug 闭环
- **里程碑验收（Milestone Gate）**：每完成一个 Milestone，Lead 须先基于 `PROJECT_STATE.md` 中记录的**里程碑起始 Commit SHA** 调用 Advisor（`review --diff <base-sha>`）执行一次跨 Story 集成审计（若发现缺陷，按下方建单边界录入 Bug 单收口后再验收），随后跑一次端到端主流程自测并汇总本里程碑交付清单，请用户集中验收。
- **缺陷建单边界（In-flight vs Escaped，仅 L2/L3 有 Tracker 时适用）**：
  - **不建 Bug 单（当场闭环）**：当前 Story 提交前，AI 通过 TDD、自测或双阶段审查发现的**本 Story 内部问题**，直接当场修复并将高风险边界固化为本 Story 自动化测试，不污染 Bug 库。
  - **必须建 Bug 单（进 TAPD / GitHub 跟踪）**：① **人工测试 / 里程碑验收 / 生产环境**发现的所有逃逸缺陷；② AI 自测意外发现的**历史已交付 Story 或其他模块**的回归/存量缺陷（禁止在当前 Story 越界顺手改，先建单留痕、收口后再修）；③ AI 自测发现但**受外部阻塞或触发 3 次熔断**、当前无法闭环的缺陷。
  - **AI 主动建单规范**：命中 ②③ 时可直接建单并在回复中回报单号；建单前须先查未关闭 Bug 防重，正文固定含**复现步骤 + 关联 Story/模块 + 报错证据**。
- **Bug 修复闭环（Systematic Debugging）**：验收或测试产生 Bug 后，禁止盲猜试错，严格按 4 步闭环处理：
  1. **先复现**：拉取未关闭 Bug，先构造最小复现步骤（优先写成一条失败的回归测试用例）；
  2. **定根因**：基于日志/代码证据确认根因，严禁靠“多试几次改代码”碰运气（连续 3 轮修复仍未复现/跑绿时触发熔断，暂停汇报）；
  3. **最小修复与高风险审计**：实施最小范围改动，跑通新增的回归用例及全量相关测试（保留真实命令输出作为证据）；**若属于高风险 Bug（涉及权限/状态机/数值精度/安全/鉴权与数据连接配置，L2/L3 必做，L1 可选）**，回归跑通后须调用 Advisor（`review`）审查修复改动，逐条核实发现，若有二次修改须重新跑通回归测试后再关单；
  4. **关单留痕**：更新 Bug 状态为已解决/待回归，评论固定注明：**① 根因 ② 修复文件 ③ 回归测试结果（附真实命令输出摘要） ④ 审计摘要（高风险 Bug 且已执行审计时填写） ⑤ 防复发经验（1 句话：为何漏测或后续测试注意点）**。

---

### Stage 9｜发布就绪与上线核对（Release Gate）
- **9.1 执行**：全部目标里程碑验收通过后，按 `templates/09_release_gate.md` 生成 `docs/09_release_gate.md`，逐项核对上线红线并生成简洁的 Release Notes。
- **9.2 强制自审清单（放行门禁）**：
  - [ ] *(L2/L3 必做)* 已调用 Advisor（`check`）复核 `09_release_gate.md` 与回滚预案，未决高级分歧已清零（若触发降级须注明）。
  - [ ] 生产环境变量、API 密钥、第三方回调地址已核对，代码中无硬编码敏感信息。
  - [ ] 数据库迁移脚本已验证幂等/可执行，备份策略已明确。
  - [ ] 生产构建（Build）与全量自动化测试通过。
  - [ ] 核心业务主干路径已在预发/生产环境完成冒烟验证。
  - [ ] 回滚方案已明确（若上线后出现 P0 故障，5 分钟内如何执行代码与数据退回）。
  - [ ] 用户回复确认放行 → 更新 `PROJECT_STATE.md` 为 `LOCKED`。
- **9.3 可选轻量复盘**：若有高价值踩坑或可复用规则，在 `docs/09_release_gate.md` 末尾补写 3~5 条要点反哺本模板库；若无则跳过，不写形式主义长文。

---

## 四、 Tracker 双轨操作手册（TAPD vs GitHub）

AI 根据 `PROJECT_STATE.md` 中的 `Tracker` 字段自动选用对应通道：

| 敏捷动作 | **TAPD 模式（`mcp-server-tapd`）** | **GitHub 模式（`gh` CLI / GitHub MCP）** |
| :--- | :--- | :--- |
| **规划里程碑** | `create_iteration` 创建 M0..Mn | 创建 Milestone（`M0`..`Mn`） |
| **创建 Story** | `create_story_or_task`（正文含 AC，不建子 Task） | 创建 Issue（标签 `story`，正文含 `- [ ] AC` 清单） |
| **拉取下一条** | `get_stories_or_tasks` 按里程碑查未完成项 | 按 Milestone 查 `open` 状态 `story` Issue |
| **标记开工** | `update_story_or_task` → `开发中` | 打标签 `in-progress` / 切出 `feat/issue-<id>` 分支 |
| **交付与留痕** | `update_story_or_task` → `测试中/已实现` + `create_comments` | 提 PR（正文 `Closes #<id>`）+ Issue/PR 评论贴逐条 AC 自测结果 |
| **Bug 闭环** | `create_bug`（按 8.2 边界建单）/ `get_bug` → 修复回归 → `update_bug` + `create_comments` | 创建/拉取 `bug` 标签 Issue → 修复回归 → PR 关联 `Fixes #<id>` + 根因评论 |
| **工具异常红线** | MCP 鉴权失败/超时：立即暂停并提示修复，不跳过留痕 | `gh`/MCP 未登录或报错：立即暂停并提示修复，不跳过留痕 |

---

## 五、 多级 Agent 协作协议（Lead · Advisor · Worker）

> 本节为现有 Stage 0~9（尤其 Stage 8.1）的**增量协作规则**，不另造第二套闭环。**L1 项目默认单线程执行（不启用并行 worktree，Advisor 仅按需可选）**。

### 5.1 Advisor 审计触发矩阵（按风险分级）

| 节点 / 任务类型 | L1 | L2 | L3 | 推荐 `agent-cast` 场景 |
| :--- | :---: | :---: | :---: | :--- |
| Stage 1 需求 / Stage 2 时序 / Stage 4 UI 规划 / Stage 5 视觉 | – | 可选 | 可选 | `check` |
| **Stage 3 PRD / Stage 6 Tech Spec / Stage 7 敏捷规划（7.3）** | – | **必须** | **必须** | `check`（审查现有方案；Stage 6 架构分歧大时可先用 `plan` 独立出方案再对照） |
| Stage 8 低风险 Story（纯 UI 样式/文案/独立文档，且不涉及鉴权、生产配置或数据连接） | 自审 | Lead 自审即可（可选 Subagent） | Lead 自审即可（可选 Subagent） | Lead 自审 / 可选只读 Subagent |
| Stage 8 普通业务 Story（常规 CRUD / 一般交互） | 自审 | 原生冷眼 Subagent（跨模块升 Advisor） | 原生冷眼 Subagent（跨模块升 Advisor） | 内置 Subagent 或 `review` |
| **Stage 8 高风险 Story（权限/状态机/数值精度/安全/鉴权与数据连接配置）** | 可选 | **必须** | **必须** | 第一关 Lead/Subagent Spec 审 → 第二关 Advisor `review` |
| **Stage 8.2 高风险 Bug（涉及权限/状态机/精度/安全/鉴权与数据连接配置）** | 可选 | **必须** | **必须** | `review`（普通 Bug 走自测回归） |
| **Milestone 验收前（跨 Story 集成）** | – | **必须** | **必须** | `review --diff <milestone-base-sha>` |
| 3 次失败熔断触发时 | 可选 | 推荐 | 推荐 | `ask` 拿第二意见（不得延后停手或替代建单） |
| **Stage 9 Release Gate** | 可选 | **必须** | **必须** | `check` |

**审计回应与高级分歧规则**：
1. **显式指定成员**：调用 `agent-cast` 时**必须显式传入 `--to <PROJECT_STATE 已授权成员> --me <Lead成员>`**，严禁省略 `--to` 导致工具按本机其他未授权顺位派发。
2. Lead 对 Advisor 返回的每条 `高 / 中` 问题须回代码/文档核实，并以固定格式留痕：`轮次/成员（底层模型） | 编号 | 级别 | 核实结论 | 处置（采纳并修复 / 不采纳+理由）`。
3. **异构两轮交叉复核（仅适用于同一审计事项的 Advisor 复核轮次，不含普通 Story 单次原生 Subagent 审查）**：
   - **模型搭配与优先级**：凡同一审计事项涉及两轮 Advisor 复核，**第 1 轮与第 2 轮必须使用底层实际模型不同的成员交叉复核**（异构判定以底层实际模型为准，而非仅看成员别名）。具体顺位以 `PROJECT_STATE.md` 已授权绑定为准：**本地 CLI 成员优先**两两组合，**兜底模型最后**（示例：本地 CLI `astra`、`claude`/`opus` 优先互为第 1/2 轮，同一模型的本地 CLI 成员优先于其他通道；`carbon` 作为最后兜底）。当剩余可用且已授权的本地 CLI 成员无法组成异构组合时，方可在已授权顺位内启用兜底模型补位；若仍无法凑成异构组合，**必须先询问用户**，严禁静默复用同一模型。
   - **第 2 轮交接方式**：因切换异构模型，第 2 轮采用新会话显式传入 `--to <第2轮异构成员> --me <Lead成员>`，并要求第 2 轮模型**先独立审查完整变更，再对照第 1 轮结论与 Lead 回应表核验闭环**（减少锚定效应），同时在交接单/消息中**必传**：① 完整范围的待审变更 ② 本轮修复摘要 ③ 第 1 轮原始审查结论与 Lead 回应表（可复用 `templates/10_task_brief.md` 复核材料区块）：
     - **代码 `review`（单 Story / Bug）**：统一传完整候选范围基线 `--diff <base-sha>`（并行模式传 `--diff <latest-main-sha>`；未推送分支可先 `amend` 进候选提交，已推送分支追加修复提交或确认 `--diff <base-sha>` 已覆盖工作区改动，严禁仅传 `--diff HEAD` 导致漏看原始改动）；
     - **文档/规划 `check`（含 Stage 7 Tracker 规划）**：直接附上修改后的方案全文或更新后的规划摘要（不依赖 Git diff）；
     - **里程碑 `review`**：修复已合入主干后传 `--diff <milestone-base-sha>`。
   - **高级问题闭环、分歧升级与第 3 轮仲裁**：
     - **高级问题闭环路径**：**首轮**被标为 `高（Blocker）` 的问题，采纳修复后必须经第 2 轮异构模型复核确认闭环；**第 2 轮**交叉查漏首次发现的 `高（Blocker）` 修复后，若属重要节点则按下方规则询问用户是否启动第 3 轮确认或直接裁决（非重要节点由用户裁决）；**第 3 轮封顶**，结果直接交用户最终拍板，不再追加轮次。
     - **未决高级分歧升级（全节点适用）**：**任意节点、任意一轮**被标为 `高（Blocker）` 且 Lead 选择不采纳、两轮异构 Advisor 就高级问题结论冲突，或 2 轮后仍未闭环的 `高` 级问题，由 Lead 独立记入 `PROJECT_STATE.md` 的“未决高级分歧”（注明已参与轮次、成员/模型与分歧摘要）并升级用户（不以第 2 轮未重复提及视为结案）；中/低级常规细节由 Lead 决定并留痕，不触发仲裁。
     - **重要节点共识失败须询问用户是否开启第 3 轮**：在重要节点（即 5.1 矩阵中 L2/L3 标为“必须”的节点：**Stage 3 PRD、Stage 6 Tech Spec、Stage 7 敏捷规划、Stage 8 高风险 Story / 8.2 高风险 Bug、Milestone 集成验收、Stage 9 Release Gate**；L1 按需），若两轮审核就高级问题无法达成共识（两轮结论冲突、Lead 不采纳任一轮高级发现或 2 轮后高级问题未闭环），Lead 须汇总两轮证据与分歧点并**明确询问用户**：① 由用户直接裁决，或 ② **启用第 3 轮仲裁审核**（优先引入未参与前两轮的第三/兜底模型，如前两轮为 `astra` + `claude`/`opus` 时第 3 轮用 `carbon`；若已无未参与前两轮的已授权模型，亦须说明并由用户指定）。未经用户同意不得自行开启第 3 轮，且须在 `PROJECT_STATE.md` 记录用户选择；**最多 3 轮封顶**。
4. **授权降级策略**：仅当单成员失败（或为满足异构补位）且备选成员在用户于 `PROJECT_STATE.md` **预先授权的自动切换顺位列表**内、且底层实际模型不与首轮重复时（且非用户本次显式点名），方可自动切换并注明原因；若用户显式点名特定成员、无已授权异构备选（含降级为原生只读 Subagent 与 Lead 同模型的情况）或整个 `agent-cast` 不可用，**必须先询问用户确认是否切换、允许同模型复核或降级为原生只读 Subagent**，严禁私自将方案/代码发往未授权模型或静默跳过。

### 5.2 Stage 8 并行执行与 Worktree 隔离协议（仅 L2 / L3）

1. **并行前置判定（全部满足才可并行，任一不满足走串行）**：
   - 属于同一 Milestone，且彼此无先后依赖；
   - Lead 已为每条拟并行 Story 列出**可改文件白名单**（无论是否 >3 文件；Windows 下统一斜杠与小写比对），确认文件集严格不相交；
   - 不涉及 DB 迁移、公共类型定义、共享路由/入口配置；
   - **外部状态隔离**：测试与运行不共享可变外部状态（独立测试库/内存库/Mock，严禁多个 Worker 共用同一 `DATABASE_URL` 或真实业务凭据/回调）；
   - 并行数不超过 `PROJECT_STATE.md` 中的并发上限（默认 `2`，稳定后可调至 `3`）。
2. **开工与派工（Lead 执行）**：
   - 先按 8.1 完成拉取 AC、阻塞检查、更新 Tracker 为 `开发中 / in-progress` 并记录 `PROJECT_STATE.md`；**先同步最新主干**（有远程时 `git fetch && git pull --ff-only`），确认已 `LOCKED` 的规格文档已提交并同步至远程主干（有分支保护走 PR），将当前与远程对齐的主干 `HEAD` 记为本批任务的**任务基线 SHA**（区分于 Milestone 启动时记录的**里程碑基线 SHA**）；
   - 直接用 `git worktree add -b <branch> <wt-path> <task-base-sha>` 创建独立 worktree 与分支（GitHub 模式分支 `feat/issue-<id>`，TAPD 模式 `story/<id>`；**并行模式不要先在主工作区 `checkout -b`**，创建前确认无同名分支或残留目录）。**路径约定**：默认放仓库外 `../<repo>-wt/<branch-slug>`；仅当受沙箱目录限制无法写仓外时，改放仓库内 `.worktrees/<branch-slug>`，且**必须在 `.gitignore` 及测试/构建/lint 配置中排除 `.worktrees/`**；
   - 若项目需要依赖目录或本地测试配置（如被 `.gitignore` 忽略的依赖/测试 `.env`），由 Lead 在派工前于该 worktree 使用**冻结安装**（如 `npm ci` / `pnpm install --frozen-lockfile`，避免改脏受 Git 追踪的 lockfile 导致 `work` 拒派）准备好干净依赖环境：**普通/低风险 Story** 缺依赖时可允许 Worker 标明未验证交 Lead 补验；**高风险 Story（强制 TDD）**必须保证 Worker 可运行测试，若无法运行测试则必须停在编写实现之前回报 Lead；
   - 按 `templates/10_task_brief.md` 填写交接单（复用 `agent-cast` 字段，AC 与外部评论放入数据隔离引用块，并传递已用失败轮次），通过 `agent-cast` 的 `work` 场景（显式 `--to <Worker成员> --me <Lead成员>`）或原生隔离 Subagent 并行派发；
   - **高风险 Story 的 TDD**：由 Worker 在干净 worktree 内先写失败测试并运行确认因预期原因失败（保留 Red 输出），再写实现跑绿（Green），避免 Lead 提前制造脏工作区导致派工被拒。
3. **Spec 变更联动**：并行期间若触发 `AGENTS.md` 第三节的 Spec 变更回流——**大改**立即暂停所有受影响 Worker 并在确认新规格后重基线；**小改**须在合并前按新规格复核候选代码。
4. **串行接管、同步主干、验证、审查与合并（Lead 逐条执行，严禁并行写主干）**：
   - **接管、边界检查与先保底提交**：Worker 回报后，Lead 先在对应 worktree 内检查 `git status` / `git diff`，确认未越界修改白名单外文件，**随即先形成本地候选提交（`Candidate Commit`，保全 Worker 全部改动及新增文件，严禁在未提交工作区撤回文件）**；**若为高风险 Story，Lead 基于 `<task-base-sha>` 另开临时校验（或从 `Candidate Commit` 上仅检出新增测试文件）跑一次亲自核验 Red 失败，确认后切回 `Candidate Commit`**；
   - **同步最新主干**：若此前已有其他并行 Story 合入主干，先在主工作区同步最新主干（GitHub 模式确认前序 PR 已合入并 `git fetch && git pull --ff-only`），**再将当前尚未推送的 Story 分支 rebase 到最新主干**（若该分支已推送远程，则改用 `git merge` / `Update branch` 同步，严禁 `git push --force`），解决潜在语义集成冲突后再往下走；
   - **最新集成态验证与双阶段审查**：Lead 在同步最新主干后的 worktree 内亲自重跑标准验证命令（证 Green）→ 执行第一关 Spec 合规审查 → 按 5.1 矩阵执行第二关质量与安全审查（传 `--diff <latest-main-sha>`，可完整覆盖全部已提交新增文件）→ 若有修复，**须重新跑通标准验证命令**（未推送分支可 `amend` 进候选提交，已推送分支追加修复提交，严禁改写远端历史）；**若第二关由 Advisor 审计且触发复核条件，按 5.1 第 3 条切换异构模型传 `--diff <latest-main-sha>`（并附本轮修复摘要、第 1 轮结论与 Lead 回应表）进入第 2 轮交叉复核**；
   - **落地单次可回滚提交**：全部通过且最终验证对应同一份代码后，Lead 将候选提交整理为 1 个干净提交（`feat(story-<id>): ...`）；TAPD 模式合入主干并更新状态与评论；GitHub 模式推送 `feat/issue-<id>` 提 PR（`Closes #<id>` + Squash Merge）并发表评论，待 PR 合入后立即切回主干执行 `git fetch && git pull --ff-only`（若等待期间有其他提交先合入，在最新主干重跑一次标准验证命令）；
   - **留痕与清理**：同步 `PROJECT_STATE.md`，确认提交已落地主干后执行 `git worktree remove <path>` 并清理本地分支（TAPD 模式 `git branch -d <branch>`；GitHub Squash Merge 模式在确认 PR 已合入后执行 `git branch -D <branch>`）。若失败需保留现场排查，在 `PROJECT_STATE.md` 注明路径与原因。
5. **熔断累计规则**：同一 Story / 同一测试 / 同一 Bug 的失败修复轮次在 `PROJECT_STATE.md` 与 `Task Brief` 中**跨 Worker 累计传递**，连续 **3 轮仍失败**时立即触发熔断停手并汇报用户，绝不因重新派工或更换 Worker 清零计数。
