# Multi-Turn Task Runner (`task-runner`)

![Multi-Turn Task Runner hero](assets/hero.png)

Multi-Turn Task Runner (`v0.6.0`) is a plugin for **Hermes Agent**, **Pi Coder (`pi`)**, **OpenAI Codex CLI (`codex`)**, and **Antigravity CLI (`agy`) / Antigravity IDE**. It slices approved specs into a `PLAN.md` file and runs queued tasks one at a time in your current checkout. The queue CLI uses only the Python 3.11+ standard library.

Read the full guides, architecture blueprint, terminal demo, and API reference on the [Starlight documentation site](https://averyfreeman.github.io/task-runner/).

## Why Task-Runner?

Multi-turn coding sessions break down when an agent tracks a ten-step plan only in chat history. Context compacts, agents skip dependencies, and a dropped session leaves half-finished work with no record of what passed. Task-Runner solves that with four rules:

1. One canonical queue on disk: `task_queue.py` parses `### Task N:` blocks from `PLAN.md` into `.task-runner/queue.json` with atomic file writes. Any turn or coding client can inspect the exact queue state with `status --json`.
2. Dependency and concurrency guards: `next` and `start` skip or reject blocked tasks. `start` also refuses to launch a second task while one is already `running`.
3. Evidence-gated completion and explicit retries: `done` requires a non-empty `--evidence` string from a real verification command. `fail` records the error and stops, so nothing retries without an explicit `retry <ID>`.
4. Worktree-free crash recovery: `run-tasks` works in your active checkout without creating worktrees, branches, commits, or background daemons. If a session stops mid-task, `recover` returns the interrupted `running` task to `pending` and leaves failed tasks untouched.

## Terminal demo

![Animated terminal demo of Multi-Turn Task Runner queue commands](site/public/demos/task-runner-demo.gif)

Watch the full walkthrough and read the step-by-step transcript on the [Terminal Demo page](https://averyfreeman.github.io/task-runner/guides/demo/), or replay [`site/public/demos/task-runner-demo.cast`](site/public/demos/task-runner-demo.cast) with `asciinema play`.

## Supported harnesses

| Priority | Harness | Installation |
| :--- | :--- | :--- |
| **1** | **Hermes Agent** | Symlink `~/.hermes/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `hermes plugins enable task-runner` |
| **2** | **Pi Coder (`pi`)** | `pi install $HOME/.agents/plugins/task-runner/plugins/task-runner` |
| **3** | **Codex CLI (`codex`)** | Register via [Governor](https://github.com/averyfreeman/plugin-governor) or `codex plugin marketplace add` |
| **4** | **Antigravity CLI (`agy`) & IDE** | Symlink `~/.gemini/config/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `agy plugin enable task-runner` |

## Quick start

```bash
# 1. Initialize the local queue from a to-tickets PLAN.md
python3 plugins/task-runner/scripts/task_queue.py init --plan PLAN.md

# 2. Find and start the next unblocked task
python3 plugins/task-runner/scripts/task_queue.py next
python3 plugins/task-runner/scripts/task_queue.py start 1

# 3. Record verified completion or failure
python3 plugins/task-runner/scripts/task_queue.py done 1 --evidence "unittest: 5 passed"
python3 plugins/task-runner/scripts/task_queue.py fail 2 --error "verification failed"

# 4. Retry a failed task or recover an interrupted session
python3 plugins/task-runner/scripts/task_queue.py retry 2
python3 plugins/task-runner/scripts/task_queue.py recover
```

Read the [plugin README](plugins/task-runner/README.md) for package commands and local test checks.

## Ecosystem companions

Task-Runner works alongside three companion plugins:

- [spec-bbq](https://github.com/averyfreeman/spec-bbq): writes specs, plans, and domain models that feed into `task-runner:to-tickets`.
- [spit-roast](https://github.com/averyfreeman/spit-roast): adds source docstrings, builds Astro Starlight documentation sites, and records deterministic terminal demos.
- [plugin-governor](https://github.com/averyfreeman/plugin-governor): syncs plugin checkouts and links them across Hermes, Pi Coder, Codex, and Antigravity.

## License

Created and maintained by Avery Freeman. Released under the [MIT License](LICENSE).

Repository: [github.com/averyfreeman/task-runner](https://github.com/averyfreeman/task-runner)
