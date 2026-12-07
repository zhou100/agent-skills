#!/usr/bin/env python3
"""Automated unit and integration tests for agent-skills."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MANAGER = REPO_ROOT / "scripts" / "lib" / "manager.py"


def run_manager(*args: str, repo: Path = REPO_ROOT, home: Path | None = None) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, str(MANAGER), "--repo", str(repo), *args]
    if home is not None:
        cmd.extend(["--home", str(home)])
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)


def init_temp_git_repo(src_repo: Path, dst_repo: Path) -> str:
    shutil.copytree(
        src_repo,
        dst_repo,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
    )
    subprocess.run(["git", "-C", str(dst_repo), "init", "-b", "main"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    subprocess.run(["git", "-C", str(dst_repo), "config", "user.name", "Test User"], check=True)
    subprocess.run(["git", "-C", str(dst_repo), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(dst_repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(dst_repo), "commit", "-m", "Baseline"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = subprocess.check_output(["git", "-C", str(dst_repo), "rev-parse", "HEAD"], text=True).strip()
    return out


class TestRepositoryValidation(unittest.TestCase):
    def test_validate_passes_on_canonical_repo(self) -> None:
        res = run_manager("validate")
        self.assertEqual(res.returncode, 0, f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
        self.assertIn("All validation checks PASSED.", res.stdout)

    def test_activation_cases_cover_required_scenarios(self) -> None:
        data = json.loads((REPO_ROOT / "evals" / "cases" / "skill-activation-cases.json").read_text(encoding="utf-8"))
        by_id = {c["id"]: c for c in data["cases"]}
        self.assertIn("graph-engineering", by_id["neg-simple-bug-fix"]["must_not_activate"])
        self.assertEqual(by_id["neg-simple-bug-fix"]["expected_activate"], [])
        self.assertIn("loop-engineering", by_id["pos-runaway-agent-loop"]["expected_activate"])
        self.assertEqual(
            set(by_id["pos-production-agent-release"]["expected_activate"]),
            {"agent-evaluation", "production-hardening"},
        )
        self.assertIn("memory-design", by_id["pos-memory-architecture"]["expected_activate"])
        self.assertIn("independent-review", by_id["pos-pull-request-review"]["expected_activate"])

    def test_secret_scanner_detects_leaked_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            temp_repo = Path(tmp) / "repo"
            init_temp_git_repo(REPO_ROOT, temp_repo)
            fake_secret = "gh" + "p_" + "A1B2C3D4E5F6G7H8I9J0K1L2M3N4"
            (temp_repo / "docs" / "leaked.md").write_text(f"token={fake_secret}\n", encoding="utf-8")
            res = run_manager("validate", repo=temp_repo)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("Potential secret", res.stdout)

    def test_validator_detects_duplicate_skill_and_broken_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            temp_repo = Path(tmp) / "repo"
            init_temp_git_repo(REPO_ROOT, temp_repo)
            dup_dir = temp_repo / "skills" / "dup-copy"
            dup_dir.mkdir(parents=True)
            (dup_dir / "SKILL.md").write_text(
                (temp_repo / "skills" / "loop-engineering" / "SKILL.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (temp_repo / "docs" / "broken.md").write_text("See [missing](./does-not-exist.md).\n", encoding="utf-8")
            res = run_manager("validate", repo=temp_repo)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("Duplicate skill name 'loop-engineering'", res.stdout)
            self.assertIn("broken link './does-not-exist.md'", res.stdout)


class TestInstallSyncRollback(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = self.tmp / "repo"
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.rev = init_temp_git_repo(REPO_ROOT, self.repo)

        # Simulate installed Antigravity & Claude Code config dirs (Codex remains uninstalled)
        (self.home / ".gemini" / "config").mkdir(parents=True)
        (self.home / ".claude").mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_dirty_tree_blocked_without_allow_dirty(self) -> None:
        (self.repo / "UNTRACKED.txt").write_text("unreviewed\n", encoding="utf-8")
        res = run_manager("install", "--agent", "antigravity", repo=self.repo, home=self.home)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("dirty Git working tree", res.stderr)

        # Dry run is still permitted on a dirty tree
        dry = run_manager("install", "--agent", "antigravity", "--dry-run", repo=self.repo, home=self.home)
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertFalse((self.home / ".gemini" / "GEMINI.md").exists())

    def test_uninstalled_codex_skipped_safely(self) -> None:
        res = run_manager("install", "--agent", "codex", repo=self.repo, home=self.home)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Skipping 'codex'", res.stdout)
        self.assertFalse((self.home / ".codex").exists())
        self.assertFalse((self.home / ".agents").exists())

    def test_install_preserves_user_content_idempotent_and_rollback(self) -> None:
        gemini_md = self.home / ".gemini" / "GEMINI.md"
        original_user_rules = "# My Personal Rules\n\nAlways keep commit messages concise.\n"
        gemini_md.write_text(original_user_rules, encoding="utf-8")

        # Unrelated user skill that must remain untouched
        user_skill = self.home / ".gemini" / "config" / "skills" / "my-custom-skill"
        user_skill.mkdir(parents=True)
        (user_skill / "SKILL.md").write_text("---\nname: my-custom-skill\ndescription: Custom.\n---\n", encoding="utf-8")

        # 1. Dry-run creates nothing
        dry = run_manager("install", "--agent", "antigravity", "--dry-run", repo=self.repo, home=self.home)
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertEqual(gemini_md.read_text(encoding="utf-8"), original_user_rules)
        self.assertFalse((self.home / ".agent-skills").exists())

        # 2. Real install
        res = run_manager("install", "--agent", "antigravity", repo=self.repo, home=self.home)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

        new_text = gemini_md.read_text(encoding="utf-8")
        self.assertTrue(new_text.startswith(original_user_rules.rstrip("\n")))
        self.assertIn("<!-- BEGIN agent-skills:managed -->", new_text)
        self.assertIn(self.rev[:12], new_text)
        self.assertTrue((self.home / ".gemini" / "config" / "skills" / "loop-engineering").is_symlink())
        self.assertTrue((user_skill / "SKILL.md").is_file())

        # Validate installed state
        val = run_manager("validate", "--check-installed", repo=self.repo, home=self.home)
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)

        # 3. Idempotent re-run produces 0 changes and 0 extra backups
        backups_before = list((self.home / ".agent-skills" / "backups").iterdir())
        res2 = run_manager("sync", "--agent", "antigravity", repo=self.repo, home=self.home)
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertIn("Already up to date", res2.stdout)
        backups_after = list((self.home / ".agent-skills" / "backups").iterdir())
        self.assertEqual(len(backups_before), len(backups_after))

        # 4. Rollback restores original file byte-for-byte and removes newly created skill symlinks
        rb = run_manager("rollback", repo=self.repo, home=self.home)
        self.assertEqual(rb.returncode, 0, rb.stdout + rb.stderr)
        self.assertEqual(gemini_md.read_text(encoding="utf-8"), original_user_rules)
        self.assertFalse((self.home / ".gemini" / "config" / "skills" / "loop-engineering").exists())
        self.assertFalse((self.home / ".gemini" / "config" / "skills" / "loop-engineering").is_symlink())
        self.assertTrue((user_skill / "SKILL.md").is_file())
        self.assertFalse((self.home / ".agent-skills" / "state.json").exists())

    def test_conflict_detection_blocks_overwrite(self) -> None:
        # Unmanaged skill directory with same name as a repo skill
        conflict_dir = self.home / ".claude" / "skills" / "tool-engineering"
        conflict_dir.mkdir(parents=True)
        (conflict_dir / "SKILL.md").write_text("user version\n", encoding="utf-8")

        res = run_manager("install", "--agent", "claude-code", repo=self.repo, home=self.home)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Conflicting configurations detected", res.stdout)
        self.assertEqual((conflict_dir / "SKILL.md").read_text(encoding="utf-8"), "user version\n")
        self.assertFalse((self.home / ".claude" / "CLAUDE.md").exists())

        # Corrupted managed markers in CLAUDE.md
        shutil.rmtree(conflict_dir)
        claude_md = self.home / ".claude" / "CLAUDE.md"
        claude_md.write_text("<!-- BEGIN agent-skills:managed -->\nbroken\n", encoding="utf-8")
        res2 = run_manager("install", "--agent", "claude-code", repo=self.repo, home=self.home)
        self.assertNotEqual(res2.returncode, 0)
        self.assertIn("Malformed or duplicate managed section markers", res2.stdout)

    def test_copy_mode_and_local_drift_conflict(self) -> None:
        res = run_manager(
            "install",
            "--agent",
            "codex",
            "--allow-uninstalled",
            "--mode",
            "copy",
            repo=self.repo,
            home=self.home,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        copied_skill = self.home / ".agents" / "skills" / "memory-design" / "SKILL.md"
        self.assertTrue(copied_skill.is_file())
        self.assertFalse((self.home / ".agents" / "skills" / "memory-design").is_symlink())

        # Local user edit to copied skill triggers conflict detection on sync
        copied_skill.write_text(copied_skill.read_text(encoding="utf-8") + "\n# local edit\n", encoding="utf-8")
        res2 = run_manager(
            "sync",
            "--agent",
            "codex",
            "--allow-uninstalled",
            "--mode",
            "copy",
            repo=self.repo,
            home=self.home,
        )
        self.assertNotEqual(res2.returncode, 0)
        self.assertIn("locally modified", res2.stdout)

    def test_sync_prunes_removed_skill_and_updates_revision(self) -> None:
        res = run_manager("install", "--agent", "antigravity", repo=self.repo, home=self.home)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue((self.home / ".gemini" / "config" / "skills" / "memory-design").is_symlink())

        # Remove a skill in repo and commit
        shutil.rmtree(self.repo / "skills" / "memory-design")
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-m", "Remove memory-design"], check=True, stdout=subprocess.PIPE)
        new_rev = subprocess.check_output(["git", "-C", str(self.repo), "rev-parse", "HEAD"], text=True).strip()

        res2 = run_manager("sync", repo=self.repo, home=self.home)
        self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
        self.assertFalse((self.home / ".gemini" / "config" / "skills" / "memory-design").is_symlink())
        state = json.loads((self.home / ".agent-skills" / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["agents"]["antigravity"]["pinned_revision"], new_rev)

    def test_positional_targets_and_aliases(self) -> None:
        # 'agy' -> antigravity, 'claude' -> claude-code
        res_agy = run_manager("sync", "agy", repo=self.repo, home=self.home)
        self.assertEqual(res_agy.returncode, 0, res_agy.stdout + res_agy.stderr)
        self.assertTrue((self.home / ".gemini" / "GEMINI.md").is_file())
        self.assertTrue((self.home / ".gemini" / "config" / "skills" / "tool-engineering").is_symlink())

        res_claude = run_manager("sync", "claude", repo=self.repo, home=self.home)
        self.assertEqual(res_claude.returncode, 0, res_claude.stdout + res_claude.stderr)
        self.assertTrue((self.home / ".claude" / "CLAUDE.md").is_file())
        self.assertTrue((self.home / ".claude" / "skills" / "tool-engineering").is_symlink())

        res_codex = run_manager("sync", "codex", "--allow-uninstalled", repo=self.repo, home=self.home)
        self.assertEqual(res_codex.returncode, 0, res_codex.stdout + res_codex.stderr)
        self.assertTrue((self.home / ".codex" / "AGENTS.md").is_file())
        self.assertTrue((self.home / ".agents" / "skills" / "tool-engineering").is_symlink())

        bad = run_manager("sync", "unknown-tool", repo=self.repo, home=self.home)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("Unknown agent 'unknown-tool'", bad.stderr)


if __name__ == "__main__":
    unittest.main()
