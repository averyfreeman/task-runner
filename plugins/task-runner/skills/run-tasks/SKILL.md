---
name: run-tasks
description: Run a to-tickets PLAN.md one task at a time in the current checkout with a persistent queue, status, retry, and crash recovery.
---

# Run tasks

Use this skill after `to-tickets` writes `PLAN.md`. Work in the current checkout. Do not create worktrees, switch branches, push, or merge.

## When to use

Use this skill for a `PLAN.md` with `### Task N:` blocks. Use one task per turn unless the user asks for batch execution.

## Procedure

Run from the repository root. Use the plugin-root path if your host does not expand `${PLUGIN_ROOT}`:

```bash
python3 <plugin-root>/scripts/task_queue.py init --plan PLAN.md
python3 <plugin-root>/scripts/task_queue.py status --json
python3 <plugin-root>/scripts/task_queue.py next
python3 <plugin-root>/scripts/task_queue.py start <ID>
python3 <plugin-root>/scripts/task_queue.py done <ID> --evidence "command: result"
python3 <plugin-root>/scripts/task_queue.py fail <ID> --error "reason"
python3 <plugin-root>/scripts/task_queue.py retry <ID>
python3 <plugin-root>/scripts/task_queue.py recover
```

1. Run `status --json` to read the queue.
2. Run `next`. If it exits non-zero, report the queue state and ask if you should retry a failed task.
3. Run `start <ID>`, then read the matching `### Task <ID>:` block from `PLAN.md`.
4. Do the task. Use `spec-bbq:test-driven-development` when available.
5. Run the task verification command. If it passes, run `done <ID> --evidence "command: result"`. If it fails, run `fail <ID> --error "reason"`.
6. After an interruption, run `recover`. Tasks left in running state return to `pending` with a recovery note. Failed tasks need an explicit `retry <ID>`.

## Boundaries

- Run one task at a time.
- Do not mark a task done without real command output in `--evidence`.
- Do not retry automatically.
- Do not create worktrees or run branch, commit, merge, or push operations.
- Stop before destructive, security-sensitive, or external side effects.
