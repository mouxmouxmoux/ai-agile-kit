#!/usr/bin/env python3
"""Offline unit tests for tools/agile_cast.py (named verify_*.py to avoid pytest auto-collection)."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agile_cast as ac  # noqa: E402


SAMPLE_STATE_MD = """# 项目状态中枢（PROJECT_STATE.md）

## 1. 项目基础配置（Stage 0 初始化）

| 配置项 | 当前值 | 说明 |
| :--- | :--- | :--- |
| **项目名称** | `Demo` | 演示 |
| **项目分级** | `L3` | 全栈 |
| **Tracker 项目标识** | `待填写` | 后期填 |
| **并行与审计策略** | `并发上限: 2 \\| 审计: 按风险分级` | 说明 |

### 1.1 多 Agent 成员声明表（Stage 0 确认；表格行序为同级顺位）

| 成员名 | 模型家族 | 底层模型说明 | 授权用途（逗号分隔） |
| :--- | :--- | :--- | :--- |
| `antigravity` | `google` | `gemini-4-neon` | `lead` |
| `dsh` | `deepseek` | `deepseek-reasoner` | `worker` |
| `sol` | `openai` | `gpt-6.2-sol` | `worker, light-review` |
| `astra` | `openai` | `gpt-6.3-astra` | `deep-review, cross-review` |
| `opus` | `anthropic` | `claude-opus-5-5` | `deep-review, cross-review` |
| `carbon` | `google` | `gemini-4-carbon-high` | `fallback, arbiter` |

## 2. 阶段门禁状态表

| 阶段 | 阶段名称 | 状态 | 定稿产物路径 | 定稿日期 |
| :--- | :--- | :--- | :--- | :--- |
| Stage 0 | 启动 | `LOCKED` | `PROJECT_STATE.md` | 2026-12-30 |
| Stage 1 | 需求 | `LOCKED` | `docs/01.md` | 2026-12-30 |
| Stage 2 | 时序 | `LOCKED` | `docs/02.md` | 2026-12-30 |
| Stage 3 | PRD | `LOCKED` | `docs/03.md` | 2026-12-30 |
| Stage 4 | UI | `LOCKED` | `docs/04.md` | 2026-12-30 |
| Stage 5 | 视觉 | `LOCKED` | `docs/DESIGN.md` | 2026-12-30 |
| Stage 6 | 技术 | `LOCKED` | `docs/06.md` | 2026-12-30 |
| Stage 7 | 敏捷 | `LOCKED` | Tracker | 2026-12-30 |

## 3. 开发期实时进度

- **未决高级分歧（待用户裁决）**：`story-101 | 金额舍入边界分歧 | R1 astra, R2 opus | 用户选择：启用第3轮(carbon)` *(格式：`<节点/Story> | 分歧摘要 | 已参与轮次与成员 | 用户选择：直接裁决 / 启用第3轮(<成员>)`)*
"""


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return proc.stdout.strip()


def _make_repo(tmp: Path, state_md: str = SAMPLE_STATE_MD) -> Tuple[Path, Path]:
    repo = tmp / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Tester")
    (repo / ".gitignore").write_text(".ai-agile/\n.worktrees/\n.env\nnode_modules/\n", encoding="utf-8")
    (repo / "PROJECT_STATE.md").write_text(state_md, encoding="utf-8")
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "src" / "b.py").write_text("y = 2\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "init")
    fake_cast = tmp / "cast.py"
    fake_cast.write_text("# dummy cast\n", encoding="utf-8")
    return repo, fake_cast


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ac.main(argv)
    return code, out.getvalue(), err.getvalue()


class TestRoutingAndParsing(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.state_path = self.root / "PROJECT_STATE.md"
        self.state_path.write_text(SAMPLE_STATE_MD, encoding="utf-8")
        self.state = ac.parse_project_state(self.state_path)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_parse_state_ignores_later_placeholders_and_parses_escaped_pipes(self) -> None:
        self.assertEqual(self.state.level, "L3")
        self.assertEqual(self.state.concurrency_limit, 2)
        self.assertEqual([m.name for m in self.state.members], ["antigravity", "dsh", "sol", "astra", "opus", "carbon"])
        self.assertEqual(len(self.state.disputes), 1)
        self.assertEqual(self.state.disputes[0].key, "story-101")
        self.assertEqual(self.state.disputes[0].r3_member, "carbon")

    def test_normalize_model_strips_all_effort_suffixes(self) -> None:
        for suf in ("-low", "-medium", "-high", "-xhigh", "-max", "-none"):
            self.assertEqual(ac.normalize_model(f"gemini-4-carbon{suf}"), "gemini-4-carbon")

    def test_route_cross_family_priority_and_skip_member(self) -> None:
        # Executor is sol (openai) -> deep-review prefers opus (anthropic) over astra (openai)
        d1 = ac.route_review(
            self.state,
            level=None,
            target_type="story",
            target_id="101",
            gate="quality",
            risk="高",
            round_num=1,
            executor="sol",
        )
        self.assertEqual(d1.member, "opus")
        self.assertEqual(d1.scene, "review")

        # Skip opus -> falls to astra (same family as sol, different model)
        d2 = ac.route_review(
            self.state,
            level=None,
            target_type="story",
            target_id="101",
            gate="quality",
            risk="high",
            round_num=1,
            executor="sol",
            skip_members={"opus"},
        )
        self.assertEqual(d2.member, "astra")
        self.assertTrue(d2.same_family_fallback)

    def test_route_l1_rules_and_bug_regression_skip(self) -> None:
        # L1 skipped stage
        with self.assertRaises(ac.AgileCastError):
            ac.route_review(self.state, level="L1", target_type="stage", target_id="3", gate="stage", risk="normal", round_num=1)
        # L1 milestone rejected
        with self.assertRaises(ac.AgileCastError):
            ac.route_review(self.state, level="L1", target_type="milestone", target_id="M1", gate="quality", risk="normal", round_num=1)
        # L1 high-risk story uses light-review (sol)
        d_l1 = ac.route_review(
            self.state, level="L1", target_type="story", target_id="1", gate="quality", risk="high", round_num=1, executor="dsh"
        )
        self.assertEqual(d_l1.member, "sol")
        self.assertEqual(d_l1.role_used, "light-review")

        # Low & normal bug with regression test skips external review
        for r in ("low", "normal"):
            d_bug = ac.route_review(
                self.state,
                level="L3",
                target_type="bug",
                target_id="12",
                gate="quality",
                risk=r,
                round_num=1,
                has_regression_test=True,
            )
            self.assertTrue(d_bug.skip)

    def test_route_cross_module_and_round3_and_plan_scene(self) -> None:
        # Cross-module normal story upgrades R1 quality to deep-review, but rejects R3
        d_cm = ac.route_review(
            self.state,
            level="L3",
            target_type="story",
            target_id="102",
            gate="quality",
            risk="normal",
            round_num=1,
            cross_module=True,
            executor="dsh",
        )
        self.assertEqual(d_cm.member, "astra")
        with self.assertRaises(ac.AgileCastError):
            ac.route_review(
                self.state,
                level="L3",
                target_type="story",
                target_id="102",
                gate="quality",
                risk="normal",
                round_num=3,
                cross_module=True,
            )

        # R3 valid dispute in PROJECT_STATE.md routes to carbon
        d_r3 = ac.route_review(
            self.state,
            level="L3",
            target_type="story",
            target_id="101",
            gate="quality",
            risk="high",
            round_num=3,
            executor="dsh",
            prev_reviewers=["astra", "opus"],
        )
        self.assertEqual(d_r3.member, "carbon")
        self.assertEqual(d_r3.role_used, "arbiter")

        # Stage 6 plan scene
        d_plan = ac.route_review(
            self.state, level="L3", target_type="stage", target_id="6", gate="plan", risk="normal", round_num=1
        )
        self.assertEqual(d_plan.scene, "plan")

        # Unlisted override rejected unless explicitly allowed
        with self.assertRaises(ac.AgileCastError):
            ac.route_review(
                self.state,
                level="L3",
                target_type="stage",
                target_id="1",
                gate="stage",
                risk="normal",
                round_num=1,
                override_member="unknown_bot",
            )
        d_ov = ac.route_review(
            self.state,
            level="L3",
            target_type="stage",
            target_id="1",
            gate="stage",
            risk="normal",
            round_num=1,
            override_member="unknown_bot",
            allow_unlisted_override=True,
        )
        self.assertEqual(d_ov.member, "unknown_bot")
        self.assertTrue(d_ov.unlisted_override)


class TestWhitelistValidation(unittest.TestCase):
    def test_whitelist_rules(self) -> None:
        # Allows brackets in filename, rejects glob, .., drive, forbidden paths
        ac.validate_and_normalize_whitelist_entry("src/pages/[id]/page.tsx")
        for bad in (
            "src/*.py",
            "src/a?.py",
            "../outside.py",
            "/etc/passwd",
            "C:foo.py",
            ".",
            ".git",
            ".git/config",
            ".ai-agile/board/x.md",
            ".worktrees/a",
            "docs/03_prd.md",
            "tools/agile_cast.py",
            "PROJECT_STATE.md",
        ):
            with self.assertRaises(ac.AgileCastError, msg=f"should reject {bad}"):
                ac.validate_and_normalize_whitelist_entry(bad)

        # Parent-child overlap & case-insensitive overlap
        with self.assertRaises(ac.AgileCastError):
            ac.check_whitelist_disjoint({"1": ["src/auth/"], "2": ["SRC/AUTH/login.py"]})


class TestEndToEndGitWorkflows(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo, self.cast_py = _make_repo(self.root)
        self.base_sha = _git(self.repo, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_batch(self, stories: list[dict]) -> Path:
        p = self.root / "batch.json"
        p.write_text(
            json.dumps(
                {
                    "batch_id": "b1",
                    "milestone": "M1",
                    "task_base_sha": self.base_sha,
                    "stories": stories,
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return p

    def test_dry_run_writes_nothing_and_env_guard_blocks_database_url(self) -> None:
        batch = self._write_batch(
            [
                {
                    "id": "101",
                    "risk": "normal",
                    "branch": "story/101",
                    "wt_path": str(self.root / "wt-101"),
                    "whitelist": ["src/a.py"],
                    "no_shared_schema_or_entry": True,
                    "no_dependencies": True,
                    "external_isolation_note": "sqlite in-memory",
                }
            ]
        )
        old_env = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = "postgres://prod"
        try:
            code, _, err = _run_cli(["--repo", str(self.repo), "preflight", "--plan", str(batch)])
            self.assertNotEqual(code, 0)
            self.assertIn("DATABASE_URL", err)

            code, out, _ = _run_cli(
                [
                    "--repo",
                    str(self.repo),
                    "--cast-path",
                    str(self.cast_py),
                    "--dry-run",
                    "prepare-work",
                    "--plan",
                    str(batch),
                    "--me",
                    "antigravity",
                    "--allow-inherited-env",
                ]
            )
            self.assertEqual(code, 0)
            self.assertIn("[DRY-RUN]", out)
            self.assertFalse((self.root / "wt-101").exists())
            self.assertFalse((self.repo / ".ai-agile").exists())
        finally:
            if old_env is None:
                os.environ.pop("DATABASE_URL", None)
            else:
                os.environ["DATABASE_URL"] = old_env

    def test_prepare_work_verify_guard_single_commit_isolation_and_shared_env_violation(self) -> None:
        wt1 = self.root / "wt-101"
        wt2 = self.root / "wt-102"
        batch = self._write_batch(
            [
                {
                    "id": "101",
                    "risk": "normal",
                    "branch": "story/101",
                    "wt_path": str(wt1),
                    "whitelist": ["src/a.py", "src/newdir/"],
                    "no_shared_schema_or_entry": True,
                    "no_dependencies": True,
                    "external_isolation_note": "mock",
                },
                {
                    "id": "102",
                    "risk": "normal",
                    "branch": "story/102",
                    "wt_path": str(wt2),
                    "whitelist": ["src/b.py"],
                    "no_shared_schema_or_entry": True,
                    "no_dependencies": True,
                    "external_isolation_note": "mock",
                },
            ]
        )
        # Create ignored .env in main repo before prepare-work
        (self.repo / ".env").write_text("SECRET=1\n", encoding="utf-8")

        code, out, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "--cast-path",
                str(self.cast_py),
                "prepare-work",
                "--plan",
                str(batch),
                "--me",
                "antigravity",
            ]
        )
        self.assertEqual(code, 0, err)
        digest_line = [ln for ln in out.splitlines() if ln.startswith("--baseline-digest ")][0]
        digest = digest_line.split(" ", 1)[1].strip()

        # Story 101 edits whitelisted file + creates file in whitelisted dir
        (wt1 / "src" / "a.py").write_text("x = 99\n", encoding="utf-8")
        (wt1 / "src" / "newdir").mkdir()
        (wt1 / "src" / "newdir" / "ok.py").write_text("ok = True\n", encoding="utf-8")
        # Story 102 illegally commits in its own worktree -> should ONLY fail 102, NOT trigger SHARED_ENV_VIOLATION!
        (wt2 / "src" / "b.py").write_text("y = 99\n", encoding="utf-8")
        _git(wt2, "add", "src/b.py")
        _git(wt2, "commit", "-m", "illegal worker commit")

        code, out, _ = _run_cli(
            [
                "--repo",
                str(self.repo),
                "verify-guard",
                "--plan",
                str(batch),
                "--baseline-digest",
                digest,
                "--results",
                "101:0,102:3",
            ]
        )
        self.assertEqual(code, 1)
        self.assertIn("[GUARD_PASSED] story=101", out)
        self.assertIn("[FAILED_ABORTED] story=102", out)
        self.assertNotIn("SHARED_ENV_VIOLATION", out)

        # Now tamper with ignored .env in main repo -> MUST trigger SHARED_ENV_VIOLATION
        (self.repo / ".env").write_text("SECRET=TAMPERED\n", encoding="utf-8")
        code, out, _ = _run_cli(
            [
                "--repo",
                str(self.repo),
                "verify-guard",
                "--plan",
                str(batch),
                "--baseline-digest",
                digest,
                "--results",
                "101:0,102:0",
            ]
        )
        self.assertEqual(code, 2)
        self.assertIn("SHARED_ENV_VIOLATION", out)

        # Discard aborted worktrees cleanly
        for sid, wt, br in (("101", wt1, "story/101"), ("102", wt2, "story/102")):
            code, _, err = _run_cli(
                [
                    "--repo",
                    str(self.repo),
                    "cleanup",
                    "--story",
                    sid,
                    "--wt-path",
                    str(wt),
                    "--branch",
                    br,
                    "--discard-aborted",
                ]
            )
            self.assertEqual(code, 0, err)
            self.assertFalse(wt.exists())

    def test_prepare_review_diff_guards_and_cleanup_squash_safety(self) -> None:
        # Prepare draft skips preflight and outputs cast.py run ask
        prompt_f = self.root / "draft_prompt.md"
        prompt_f.write_text("起草 PRD", encoding="utf-8")
        code, out, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "--cast-path",
                str(self.cast_py),
                "prepare-draft",
                "--stage",
                "3",
                "--prompt-file",
                str(prompt_f),
                "--me",
                "antigravity",
            ]
        )
        self.assertEqual(code, 0, err)
        self.assertIn(" run ask ", out)

        # Create feature branch with a candidate commit
        wt = self.root / "wt-201"
        _git(self.repo, "worktree", "add", "-b", "feat/issue-201", str(wt), self.base_sha)
        (wt / "src" / "a.py").write_text("x = 201\n", encoding="utf-8")
        # Dirty worktree -> prepare-review must reject
        code, _, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "--cast-path",
                str(self.cast_py),
                "prepare-review",
                "--me",
                "antigravity",
                "--target-type",
                "story",
                "--target-id",
                "201",
                "--gate",
                "spec",
                "--dir",
                str(wt),
                "--diff",
                self.base_sha,
            ]
        )
        self.assertNotEqual(code, 0)
        self.assertIn("未提交改动", err)

        # Commit candidate -> prepare-review succeeds
        _git(wt, "add", "src/a.py")
        _git(wt, "commit", "-m", "feat(story-201): update a")
        cand_sha = _git(wt, "rev-parse", "HEAD")

        code, out, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "--cast-path",
                str(self.cast_py),
                "prepare-review",
                "--me",
                "antigravity",
                "--target-type",
                "story",
                "--target-id",
                "201",
                "--gate",
                "spec",
                "--executor",
                "dsh",
                "--dir",
                str(wt),
                "--diff",
                self.base_sha,
            ]
        )
        self.assertEqual(code, 0, err)
        self.assertIn("--to sol", out)
        self.assertIn(f"--diff {self.base_sha}", out)

        # Cleanup without merge -> rejected
        code, _, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "cleanup",
                "--story",
                "201",
                "--wt-path",
                str(wt),
                "--branch",
                "feat/issue-201",
            ]
        )
        self.assertNotEqual(code, 0)
        self.assertIn("尚未成为 main 的祖先", err)
        self.assertTrue(wt.exists())  # Worktree must NOT be deleted when check fails

        # Squash merge confirmed with wrong --merged-head -> rejected
        code, _, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "cleanup",
                "--story",
                "201",
                "--wt-path",
                str(wt),
                "--branch",
                "feat/issue-201",
                "--confirm-pr-merged",
                "--merged-head",
                self.base_sha,
            ]
        )
        self.assertNotEqual(code, 0)
        self.assertIn("不一致", err)

        # Squash merge confirmed with exact HEAD -> succeeds
        code, _, err = _run_cli(
            [
                "--repo",
                str(self.repo),
                "cleanup",
                "--story",
                "201",
                "--wt-path",
                str(wt),
                "--branch",
                "feat/issue-201",
                "--confirm-pr-merged",
                "--merged-head",
                cand_sha,
            ]
        )
        self.assertEqual(code, 0, err)
        self.assertFalse(wt.exists())


if __name__ == "__main__":
    unittest.main()
