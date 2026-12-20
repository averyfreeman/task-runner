from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "task_queue.py"
PLAN = """# Demo Plan

### Task 1: First slice

**Blocked by:** None (can start immediately)

Build the first slice.

### Task 2: Second slice

**Blocked by:** Task 1

Build the second slice.
"""


class TaskQueueTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "PLAN.md").write_text(PLAN, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            text=True,
            capture_output=True,
        )

    def state(self) -> dict:
        return json.loads((self.root / ".task-runner" / "queue.json").read_text(encoding="utf-8"))

    def test_init_parses_dependencies_and_next_order(self) -> None:
        self.assertEqual(self.run_cli("init", "--plan", "PLAN.md").returncode, 0)
        data = self.state()
        self.assertEqual([t["id"] for t in data["tasks"]], [1, 2])
        self.assertEqual(data["tasks"][1]["blocked_by"], [1])
        proc = self.run_cli("next")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("1: First slice", proc.stdout)

    def test_start_done_and_unblock(self) -> None:
        self.run_cli("init", "--plan", "PLAN.md")
        self.assertEqual(self.run_cli("start", "1").returncode, 0)
        self.assertEqual(self.run_cli("done", "1", "--evidence", "pytest: 1 passed").returncode, 0)
        proc = self.run_cli("next")
        self.assertEqual(proc.returncode, 0)
        self.assertIn("2: Second slice", proc.stdout)

    def test_fail_retry_and_status_json(self) -> None:
        self.run_cli("init", "--plan", "PLAN.md")
        self.run_cli("start", "1")
        self.run_cli("done", "1", "--evidence", "ok")
        self.run_cli("start", "2")
        self.assertEqual(self.run_cli("fail", "2", "--error", "boom").returncode, 0)
        self.assertEqual(self.run_cli("next").returncode, 1)
        data = json.loads(self.run_cli("status", "--json").stdout)
        task2 = [t for t in data["tasks"] if t["id"] == 2][0]
        self.assertEqual(task2["status"], "failed")
        self.assertEqual(task2["last_error"], "boom")
        self.assertEqual(self.run_cli("retry", "2").returncode, 0)
        self.assertIn("2: Second slice", self.run_cli("next").stdout)

    def test_dependency_blocks_start(self) -> None:
        self.run_cli("init", "--plan", "PLAN.md")
        self.assertNotEqual(self.run_cli("start", "2").returncode, 0)

    def test_recover_resets_interrupted_task(self) -> None:
        self.run_cli("init", "--plan", "PLAN.md")
        self.run_cli("start", "1")
        self.assertEqual(self.run_cli("recover").returncode, 0)
        task1 = self.state()["tasks"][0]
        self.assertEqual(task1["status"], "pending")
        self.assertIn("recovered", task1["last_error"])


if __name__ == "__main__":
    unittest.main()
