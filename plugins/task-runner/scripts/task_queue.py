#!/usr/bin/env python3
"""Local queue CLI for ``to-tickets`` ``PLAN.md`` files.

Manages a schema-versioned JSON task queue (``.task-runner/queue.json`` by
default) using only the Python standard library. Supports dependency blocking,
single-active-task enforcement, evidence-gated completion, explicit retry, and
interrupted-run recovery.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

TASK_RE = re.compile(r"^### Task (\d+):\s*(.+?)\s*$", re.MULTILINE)
BLOCK_RE = re.compile(r"\*\*Blocked by:\*\*\s*(.+)")
DEFAULT_STATE = Path(".task-runner") / "queue.json"


class QueueError(Exception):
    """Raised when a queue operation violates state, dependency, or input rules."""


def now() -> str:
    """Return the current UTC timestamp formatted to whole seconds.

    Returns:
        ISO-8601 UTC timestamp string (for example, ``2026-01-01T00:00:00+00:00``).
    """
    return datetime.now(UTC).isoformat(timespec="seconds")


def parse_plan(text: str) -> list[dict]:
    """Parse ``### Task N:`` sections and dependencies from a Markdown plan.

    Each heading matching ``TASK_RE`` becomes a pending task dictionary. If the
    section body contains a ``**Blocked by:**`` line that does not mention
    ``none`` or ``can start immediately`` (case-insensitive), all integers on
    that line are extracted as blocking task IDs.

    Args:
        text: Full UTF-8 text of a ``to-tickets`` ``PLAN.md`` file.

    Returns:
        Ordered list of initialized task state dictionaries.

    Raises:
        QueueError: If no ``### Task N:`` blocks are found in ``text``.
    """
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
    """Load queue state from a JSON file on disk.

    Args:
        path: Path to the queue JSON file.

    Returns:
        Parsed queue state dictionary.

    Raises:
        QueueError: If ``path`` does not exist or is not a regular file.
    """
    if not path.is_file():
        raise QueueError(f"queue not initialized at {path}; run init first")
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    """Persist queue state atomically and refresh its ``updated_at`` timestamp.

    Writes pretty-printed JSON to a sibling ``.tmp`` file before replacing
    ``path`` so an interrupted write cannot leave a truncated queue file.

    Args:
        path: Target path for the queue JSON file.
        data: Mutable queue state dictionary to serialize.
    """
    data["updated_at"] = now()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def by_id(data: dict) -> dict[int, dict]:
    """Index all tasks in queue state by their integer task ID.

    Args:
        data: Queue state dictionary containing a ``tasks`` list.

    Returns:
        Mapping from integer task ID to task dictionary.
    """
    return {task["id"]: task for task in data["tasks"]}


def blocked(task: dict, index: dict[int, dict]) -> bool:
    """Return whether a task has any unfinished blocking dependencies.

    Args:
        task: Task dictionary containing a ``blocked_by`` list of task IDs.
        index: Mapping from task ID to task dictionary produced by ``by_id``.

    Returns:
        ``True`` if any dependency is missing or has a status other than
        ``"done"``; ``False`` otherwise.
    """
    return any(index.get(dep, {}).get("status") != "done" for dep in task["blocked_by"])


def find(data: dict, task_id: int) -> dict:
    """Look up a single task dictionary by integer ID.

    Args:
        data: Queue state dictionary.
        task_id: Numeric task identifier to locate.

    Returns:
        Matching task dictionary from ``data["tasks"]``.

    Raises:
        QueueError: If no task with ``task_id`` exists in the queue.
    """
    try:
        return by_id(data)[task_id]
    except KeyError as exc:
        raise QueueError(f"unknown task {task_id}") from exc


def cmd_init(args: argparse.Namespace, path: Path) -> None:
    """Initialize a new queue state file from a Markdown plan.

    Args:
        args: Parsed CLI arguments providing ``plan`` and ``force``.
        path: Destination path for the queue JSON file.

    Raises:
        QueueError: If ``path`` already exists without ``--force``, if the plan
            file does not exist, or if the plan contains no task blocks.
    """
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
    """Print the current queue state as a human-readable table or JSON.

    Pending tasks with unfinished dependencies are displayed as ``blocked`` in
    table output while preserving ``"pending"`` in the JSON schema.

    Args:
        args: Parsed CLI arguments providing ``json``.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the queue file has not been initialized.
    """
    data = load(path)
    if args.json:
        print(json.dumps(data, indent=2))
        return
    index = by_id(data)
    for task in data["tasks"]:
        state = "blocked" if task["status"] == "pending" and blocked(task, index) else task["status"]
        print(f"{task['id']:>3}  {state:<8} {task['title']}  attempts={task['attempts']}")


def cmd_next(args: argparse.Namespace, path: Path) -> None:
    """Print the first unblocked pending task in plan order.

    Args:
        args: Parsed CLI arguments for the ``next`` subcommand.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the queue is uninitialized or no task is ready to run.
    """
    data = load(path)
    index = by_id(data)
    ready = [t for t in data["tasks"] if t["status"] == "pending" and not blocked(t, index)]
    if not ready:
        raise QueueError("no ready task")
    task = ready[0]
    print(f"{task['id']}: {task['title']}")


def cmd_start(args: argparse.Namespace, path: Path) -> None:
    """Transition an unblocked pending task to ``running``.

    Enforces single-active-task execution, increments ``attempts``, records
    ``started_at``, and clears ``finished_at``.

    Args:
        args: Parsed CLI arguments providing ``task_id``.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If another task is already running, the task ID is unknown,
            the task is not ``pending``, or its dependencies are incomplete.
    """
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
    """Mark a running task ``done`` after validating non-empty evidence.

    Args:
        args: Parsed CLI arguments providing ``task_id`` and ``evidence``.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the task is unknown, not currently ``running``, or if
            ``--evidence`` is blank after stripping whitespace.
    """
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
    """Mark a running task ``failed`` and record its error message.

    Args:
        args: Parsed CLI arguments providing ``task_id`` and optional ``error``.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the task is unknown or not currently ``running``.
    """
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
    """Requeue a ``failed`` task back to ``pending`` for an explicit retry.

    Args:
        args: Parsed CLI arguments providing ``task_id``.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the task is unknown or its status is not ``failed``.
    """
    data = load(path)
    task = find(data, args.task_id)
    if task["status"] != "failed":
        raise QueueError(f"task {args.task_id} is {task['status']}, not failed")
    task["status"] = "pending"
    task["finished_at"] = None
    save(path, data)
    print(f"Queued task {task['id']} for retry")


def cmd_recover(args: argparse.Namespace, path: Path) -> None:
    """Reset any interrupted ``running`` tasks back to ``pending``.

    Sets ``last_error`` to ``"recovered after interrupted run"`` and clears
    ``finished_at`` on every task currently in ``running`` state. Tasks in
    ``failed`` or ``done`` state remain unchanged.

    Args:
        args: Parsed CLI arguments for the ``recover`` subcommand.
        path: Path to the queue JSON file.

    Raises:
        QueueError: If the queue file has not been initialized.
    """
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
    """Construct the top-level ``argparse`` CLI parser and subcommands.

    Registers ``init``, ``status``, ``next``, ``start``, ``done``, ``fail``,
    ``retry``, and ``recover`` along with the global ``--state`` option.

    Returns:
        Configured ``argparse.ArgumentParser`` instance.
    """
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
    """Run the ``task_queue`` CLI entrypoint and map ``QueueError`` to exit codes.

    Returns:
        ``0`` on success, ``1`` when ``next`` finds no ready task, or ``2`` for
        any other ``QueueError``.
    """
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
