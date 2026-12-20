#!/usr/bin/env python3
"""Local queue for to-tickets PLAN.md files. Stdlib only."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TASK_RE = re.compile(r"^### Task (\d+):\s*(.+?)\s*$", re.MULTILINE)
BLOCK_RE = re.compile(r"\*\*Blocked by:\*\*\s*(.+)")
DEFAULT_STATE = Path(".task-runner") / "queue.json"


class QueueError(Exception):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_plan(text: str) -> list[dict]:
    matches = list(TASK_RE.finditer(text))
    if not matches:
        raise QueueError("no '### Task N:' blocks found in plan")
    tasks = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end():end]
        blocked: list[int] = []
        block = BLOCK_RE.search(body)
        if block:
            line = block.group(1).strip()
            if "none" not in line.lower() and "can start immediately" not in line.lower():
                blocked = [int(n) for n in re.findall(r"\d+", line)]
        tasks.append(
            {
                "id": int(match.group(1)),
                "title": match.group(2).strip(),
                "blocked_by": blocked,
                "status": "pending",
                "attempts": 0,
                "last_error": None,
                "started_at": None,
                "finished_at": None,
                "evidence": None,
            }
        )
    return tasks


def load(path: Path) -> dict:
    if not path.is_file():
        raise QueueError(f"queue not initialized at {path}; run init first")
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    data["updated_at"] = now()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def by_id(data: dict) -> dict[int, dict]:
    return {task["id"]: task for task in data["tasks"]}


def blocked(task: dict, index: dict[int, dict]) -> bool:
    return any(index.get(dep, {}).get("status") != "done" for dep in task["blocked_by"])


def find(data: dict, task_id: int) -> dict:
    try:
        return by_id(data)[task_id]
    except KeyError as exc:
        raise QueueError(f"unknown task {task_id}") from exc


def cmd_init(args: argparse.Namespace, path: Path) -> None:
    if path.exists() and not args.force:
        raise QueueError(f"{path} already exists; use --force to reset")
    plan = Path(args.plan)
    if not plan.is_file():
        raise QueueError(f"plan not found: {plan}")
    tasks = parse_plan(plan.read_text(encoding="utf-8"))
    save(
        path,
        {
            "schema_version": 1,
            "plan": str(plan),
            "created_at": now(),
            "updated_at": now(),
            "tasks": tasks,
        },
    )
    print(f"Initialized {len(tasks)} task(s) in {path}")


def cmd_status(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    if args.json:
        print(json.dumps(data, indent=2))
        return
    index = by_id(data)
    for task in data["tasks"]:
        state = "blocked" if task["status"] == "pending" and blocked(task, index) else task["status"]
        print(f"{task['id']:>3}  {state:<8} {task['title']}  attempts={task['attempts']}")


def cmd_next(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    index = by_id(data)
    ready = [t for t in data["tasks"] if t["status"] == "pending" and not blocked(t, index)]
    if not ready:
        raise QueueError("no ready task")
    task = ready[0]
    print(f"{task['id']}: {task['title']}")


def cmd_start(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    index = by_id(data)
    running = [t["id"] for t in data["tasks"] if t["status"] == "running"]
    if running:
        raise QueueError(f"task {running[0]} is already running; finish or fail it first")
    task = find(data, args.task_id)
    if task["status"] != "pending":
        raise QueueError(f"task {args.task_id} is {task['status']}, not pending")
    if blocked(task, index):
        raise QueueError(f"task {args.task_id} is blocked by {task['blocked_by']}")
    task["status"] = "running"
    task["attempts"] += 1
    task["started_at"] = now()
    task["finished_at"] = None
    save(path, data)
    print(f"Started task {task['id']}: {task['title']}")


def cmd_done(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    task = find(data, args.task_id)
    if task["status"] != "running":
        raise QueueError(f"task {args.task_id} is not running")
    evidence = args.evidence.strip()
    if not evidence:
        raise QueueError("--evidence must not be empty")
    task["status"] = "done"
    task["evidence"] = evidence
    task["last_error"] = None
    task["finished_at"] = now()
    save(path, data)
    print(f"Completed task {task['id']}")


def cmd_fail(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    task = find(data, args.task_id)
    if task["status"] != "running":
        raise QueueError(f"task {args.task_id} is not running")
    task["status"] = "failed"
    task["last_error"] = args.error.strip() or "failed"
    task["finished_at"] = now()
    save(path, data)
    print(f"Failed task {task['id']}: {task['last_error']}")


def cmd_retry(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    task = find(data, args.task_id)
    if task["status"] != "failed":
        raise QueueError(f"task {args.task_id} is {task['status']}, not failed")
    task["status"] = "pending"
    task["finished_at"] = None
    save(path, data)
    print(f"Queued task {task['id']} for retry")


def cmd_recover(args: argparse.Namespace, path: Path) -> None:
    data = load(path)
    changed = 0
    for task in data["tasks"]:
        if task["status"] == "running":
            task["status"] = "pending"
            task["last_error"] = "recovered after interrupted run"
            task["finished_at"] = None
            changed += 1
    save(path, data)
    print(f"Recovered {changed} task(s)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local task queue for to-tickets PLAN.md files.")
    parser.add_argument("--state", default=None, help="queue file (default .task-runner/queue.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init")
    init.add_argument("--plan", default="PLAN.md")
    init.add_argument("--force", action="store_true")
    init.set_defaults(func=cmd_init)

    status = sub.add_parser("status")
    status.add_argument("--json", action="store_true")
    status.set_defaults(func=cmd_status)

    nxt = sub.add_parser("next")
    nxt.set_defaults(func=cmd_next)

    for name, func in (("start", cmd_start), ("done", cmd_done), ("fail", cmd_fail), ("retry", cmd_retry)):
        cmd = sub.add_parser(name)
        cmd.add_argument("task_id", type=int)
        cmd.set_defaults(func=func)

    sub.choices["done"].add_argument("--evidence", required=True)
    sub.choices["fail"].add_argument("--error", default="")

    recover = sub.add_parser("recover")
    recover.set_defaults(func=cmd_recover)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    path = Path(args.state) if args.state else DEFAULT_STATE
    try:
        args.func(args, path)
    except QueueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1 if args.command == "next" else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
