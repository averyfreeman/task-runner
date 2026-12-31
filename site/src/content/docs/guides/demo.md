---
title: Terminal Demo & Transcript
description: Deterministic fixture-backed walkthrough of task_queue.py init, status, next, start, done, fail, retry, and recover.
---

This walkthrough shows a complete task queue lifecycle against a two-task `PLAN.md` fixture where Task 2 is blocked by Task 1.

![Animated terminal demo of Multi-Turn Task Runner executing init, status, next, start, done, fail, retry, and recover](/task-runner/demos/task-runner-demo.gif)

- Download or replay the raw asciinema v2 recording: [`task-runner-demo.cast`](/task-runner/demos/task-runner-demo.cast) (`asciinema play task-runner-demo.cast`).
- Recorded against a temporary fixture workspace with deterministic timing and no personal paths or credentials.

## Fixture `PLAN.md`

```markdown
# Feature Plan

### Task 1: Add schema validator

**Blocked by:** None (can start immediately)

Validate incoming config payloads.

### Task 2: Wire CLI entrypoint

**Blocked by:** Task 1

Connect validator to the CLI command.
```

## Full Transcript

### 1. Initialize and inspect the queue

```console
$ python3 scripts/task_queue.py init --plan PLAN.md
Initialized 2 task(s) in .task-runner/queue.json

$ python3 scripts/task_queue.py status
  1  pending  Add schema validator  attempts=0
  2  blocked  Wire CLI entrypoint  attempts=0

$ python3 scripts/task_queue.py next
1: Add schema validator
```

Task 2 displays as `blocked` until Task 1 reaches `done`.

### 2. Start and verify Task 1

```console
$ python3 scripts/task_queue.py start 1
Started task 1: Add schema validator

$ python3 scripts/task_queue.py done 1 --evidence "unittest: 5 passed"
Completed task 1
```

Providing `--evidence` marks Task 1 `done` and unblocks Task 2.

### 3. Record a failure and explicitly retry Task 2

```console
$ python3 scripts/task_queue.py start 2
Started task 2: Wire CLI entrypoint

$ python3 scripts/task_queue.py fail 2 --error "missing exit code test"
Failed task 2: missing exit code test

$ python3 scripts/task_queue.py retry 2
Queued task 2 for retry
```

Failed tasks never retry automatically; `retry 2` returns Task 2 to `pending`.

### 4. Recover an interrupted run

```console
$ python3 scripts/task_queue.py start 2
Started task 2: Wire CLI entrypoint

$ python3 scripts/task_queue.py recover
Recovered 1 task(s)

$ python3 scripts/task_queue.py status
  1  done     Add schema validator  attempts=1
  2  pending  Wire CLI entrypoint  attempts=2
```

If an agent session drops mid-task, `recover` moves any `running` task back to `pending` and preserves its attempt count.
