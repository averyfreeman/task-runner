---
title: Running Tasks & Recovery
description: Operate the single-active-task loop, handle failures explicitly, and recover safely after interrupted agent sessions.
---

The `task-runner:run-tasks` skill executes a `PLAN.md` one task at a time inside the active checkout. It never creates worktrees, switches branches, commits, or pushes on its own.

## Command Reference

| Command | Behavior |
| :--- | :--- |
| `init --plan PLAN.md [--force]` | Parses `PLAN.md` and creates `.task-runner/queue.json`. Requires `--force` to overwrite an existing queue. |
| `status [--json]` | Prints a compact status table (showing blocked pending tasks as `blocked`) or the full schema-versioned JSON state. |
| `next` | Prints `<id>: <title>` for the first unblocked pending task. Exits `1` if no task is ready. |
| `start <ID>` | Marks an unblocked pending task `running`, increments `attempts`, and sets `started_at`. Fails if another task is already `running`. |
| `done <ID> --evidence "..."` | Marks a `running` task `done`, stores verification output in `evidence`, and unblocks downstream dependents. |
| `fail <ID> --error "..."` | Marks a `running` task `failed` and stores `last_error`. Failed tasks never retry automatically. |
| `retry <ID>` | Moves a `failed` task back to `pending` so it can be started again explicitly. |
| `recover` | Resets any interrupted `running` tasks back to `pending` with `last_error: "recovered after interrupted run"`. Leaves `failed` and `done` tasks unchanged. |

Pass `--state /path/to/custom-queue.json` before any subcommand to store queue state outside `.task-runner/queue.json`.

## Exit Codes

- `0`: Command succeeded.
- `1`: `next` ran cleanly, but no task is currently ready to start (either all tasks are complete or remaining tasks are blocked/failed).
- `2`: Any other `QueueError` (missing queue file, invalid transition, blocked dependency, empty `--evidence`, or unknown task ID).

## Crash Recovery Workflow

If a terminal closes, a model context resets, or a network drop interrupts an active turn:

1. Run `python3 scripts/task_queue.py status` to inspect which task was left in `running` state.
2. Run `python3 scripts/task_queue.py recover` to move the interrupted `running` task back to `pending`.
3. Inspect `git status` and `git diff` to verify partial edits, then run `next` and `start <ID>` to continue cleanly.
