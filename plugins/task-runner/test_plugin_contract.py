from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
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


if __name__ == "__main__":
    unittest.main()
