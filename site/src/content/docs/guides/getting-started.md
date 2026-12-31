---
title: Getting Started
description: Install Multi-Turn Task Runner across Hermes Agent, Pi Coder, Codex CLI, and Antigravity, then initialize your first queue.
---

Multi-Turn Task Runner ships two skills (`to-tickets` and `run-tasks`) plus a zero-dependency Python 3.11+ queue CLI (`scripts/task_queue.py`).

## Prerequisites

- Python 3.11 or newer (standard library only; no `pip` or `uv` runtime packages required)
- One of the supported coding harnesses: Hermes Agent, Pi Coder (`pi`), OpenAI Codex CLI (`codex`), or Antigravity CLI (`agy`) / IDE

## Installation

| Priority | Harness | Installation |
| :--- | :--- | :--- |
| **1** | **Hermes Agent** | Symlink `~/.hermes/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `hermes plugins enable task-runner` |
| **2** | **Pi Coder (`pi`)** | `pi install $HOME/.agents/plugins/task-runner/plugins/task-runner` |
| **3** | **Codex CLI (`codex`)** | Register via [Governor](https://github.com/averyfreeman/plugin-governor) or `codex plugin marketplace add` |
| **4** | **Antigravity CLI (`agy`) & IDE** | Symlink `~/.gemini/config/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `agy plugin enable task-runner` |

## First Queue in 60 Seconds

1. Create or generate a `PLAN.md` with `### Task N:` blocks using `task-runner:to-tickets`.
2. Initialize the local queue from your repository root:

```bash
python3 "$HOME/.agents/plugins/task-runner/plugins/task-runner/scripts/task_queue.py" init --plan PLAN.md
```

3. Inspect the queue and pick the first unblocked task:

```bash
python3 "$HOME/.agents/plugins/task-runner/plugins/task-runner/scripts/task_queue.py" status
python3 "$HOME/.agents/plugins/task-runner/plugins/task-runner/scripts/task_queue.py" next
python3 "$HOME/.agents/plugins/task-runner/plugins/task-runner/scripts/task_queue.py" start 1
```

4. Run your verification suite and record real output as evidence:

```bash
python3 "$HOME/.agents/plugins/task-runner/plugins/task-runner/scripts/task_queue.py" done 1 --evidence "unittest: 5 passed"
```

## Ecosystem Companions

- **[spec-bbq](https://github.com/averyfreeman/spec-bbq):** Produces approved specs, ADRs, and domain models that feed directly into `to-tickets`.
- **[spit-roast](https://github.com/averyfreeman/spit-roast):** Automates source docstrings, Starlight documentation sites, and deterministic terminal demos.
- **[plugin-governor](https://github.com/averyfreeman/plugin-governor):** Keeps canonical plugin clones synced and linked across every harness.
