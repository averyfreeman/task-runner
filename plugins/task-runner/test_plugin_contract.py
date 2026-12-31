from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
EXPECTED_SKILLS = {"run-tasks", "to-tickets"}
LEGACY_PATHS = ["src/long_running_tasks", "skills/long-running-tasks", "mcp.json", ".mcp.json", "mcp_config.json", "pyproject.toml", "uv.lock"]


class PluginContractTest(unittest.TestCase):
    def test_skill_inventory(self) -> None:
        skills = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
        self.assertEqual(skills, EXPECTED_SKILLS)

    def test_legacy_runner_removed(self) -> None:
        for rel in LEGACY_PATHS:
            self.assertFalse((ROOT / rel).exists(), rel)

    def test_queue_script_exists(self) -> None:
        self.assertTrue((ROOT / "scripts" / "task_queue.py").is_file())

    def test_manifest_version_parity(self) -> None:
        versions = {
            json.loads((ROOT / rel).read_text(encoding="utf-8"))["version"]
            for rel in ("plugin.json", ".codex-plugin/plugin.json", "package.json")
        }
        self.assertEqual(len(versions), 1, f"Mismatched manifest versions: {versions}")

    def test_plugin_json_omits_unknown_display_name(self) -> None:
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertNotIn("displayName", manifest)

    def test_repo_standardized_workflow_contract(self) -> None:
        agents_path = REPO_ROOT / "AGENTS.md"
        if not agents_path.is_file():
            self.skipTest("Running outside full repository checkout")
        agents = agents_path.read_text(encoding="utf-8")
        for heading in (
            "## Core Architecture & Vocabulary",
            "## Toolchain & Verification Gates",
            "## Mandatory Task, Worktree, Merge & Semver Release Workflow",
        ):
            self.assertIn(heading, agents)
        gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".worktrees/", gitignore)
        self.assertIn(".task-runner/", gitignore)
        self.assertFalse((REPO_ROOT / ".githabits.yaml").exists())
        self.assertTrue((REPO_ROOT / "site" / "astro.config.mjs").is_file())
        self.assertTrue((REPO_ROOT / ".github" / "workflows" / "pages.yml").is_file())
        spec_dir = REPO_ROOT / "specs" / "001-standardized-workflow-directives"
        self.assertTrue((spec_dir / "spec.md").is_file())
        self.assertTrue((spec_dir / "tasks.md").is_file())


if __name__ == "__main__":
    unittest.main()
