# Multi-Turn Task Runner (`task-runner`)

Multi-Turn Task Runner (`v0.6.0`) turns a `to-tickets` `PLAN.md` into a local task queue across **Hermes Agent**, **Pi Coder**, **Codex**, and **Antigravity CLI / IDE**. It runs one task at a time in the current checkout.

## Workflow

1. `spec-bbq:spec-driven-development` writes the spec.
2. `task-runner:to-tickets` writes `PLAN.md` with `### Task N:` blocks.
3. `task-runner:run-tasks` initializes `.task-runner/queue.json` with `python3 scripts/task_queue.py init --plan PLAN.md`.
4. `next` and `start` select one ready task. `done --evidence "..."` records a verified completion. `fail --error "..."` records a failure.
5. `retry ID` requeues a failed task. `recover` requeues a task left running after an interruption.
6. `status --json` shows the full queue state.

## Commands

```bash
cd "$HOME/.agents/plugins/task-runner/plugins/task-runner"
python3 scripts/task_queue.py init --plan PLAN.md
python3 scripts/task_queue.py status --json
python3 scripts/task_queue.py next
python3 scripts/task_queue.py start 1
python3 scripts/task_queue.py done 1 --evidence "pytest: 12 passed"
python3 scripts/task_queue.py fail 1 --error "verification failed"
python3 scripts/task_queue.py retry 1
python3 scripts/task_queue.py recover
```

Queue state lives in `.task-runner/queue.json` in the target repository. No worktrees, branches, commits, or background daemon are used.

## Development checks

```bash
cd "$HOME/.agents/plugins/task-runner/plugins/task-runner"
/opt/homebrew/bin/python3 -m unittest discover -s tests -v
/opt/homebrew/bin/python3 -m unittest -v test_plugin_contract
hermes plugins validate .
agy plugin validate .
```

## Attribution and license

Full documentation, terminal demo, and API reference: [averyfreeman.github.io/task-runner](https://averyfreeman.github.io/task-runner/).

Created and maintained by Avery Freeman. Source repository: [task-runner](https://github.com/averyfreeman/task-runner).

Released under the [MIT License](LICENSE), copyright © 2026 Avery Freeman.
