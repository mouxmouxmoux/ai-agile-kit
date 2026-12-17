# AI-Agile Kit（个人规格驱动敏捷开发模板库）

一套跨 AI 工具通用（Antigravity / Codex / Cursor / Claude Code）的 **Spec-Driven + 关卡制人机协同 + 奥卡姆剃刀** 项目启动模板包。

## 1 分钟上手

1. **建新项目**：在 GitHub 将本仓库设为 **Template repository**，每次新项目点击 `Use this template`（或直接复制本目录到本地新文件夹）。
2. **打开即启动**：用任意 AI 编程工具打开项目，发送第一句口令：
   > **“读取 `AGENTS.md` 和 `PROJECT_STATE.md`，按敏捷方法论启动新项目（Stage 0）。”**
3. **跨会话/换工具续接**：随时新开对话或切换 AI 工具，只需发送：
   > **“读取 `PROJECT_STATE.md`，继续当前阶段。”**

## 目录结构

```text
ai-agile-kit/
├── AGENTS.md                 # 核心宪法：奥卡姆剃刀、极简闭环、防偷跑硬锁、SSOT 变更协议
├── CLAUDE.md                 # Claude Code 入口（指向 AGENTS.md）
├── PROJECT_STATE.md          # 跨会话/跨 AI 状态中枢
├── WORKFLOW.md               # Stage 0~9 全流程 SOP + 分级裁剪 + 每阶段内置自审清单 + TAPD/GitHub 双轨手册
└── templates/                # 6 份面向 AI 可执行的精炼文档模板（产物统一输出到新项目的 docs/ 目录）
    ├── 01_requirements.md
    ├── 02_sequence.md
    ├── 03_prd.md
    ├── 04_ui_spec.md
    ├── 06_tech_spec.md
    └── 09_release_gate.md
```
