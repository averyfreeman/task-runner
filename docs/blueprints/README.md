# Architecture Blueprint (`task-runner`)

This blueprint documents the core components, boundaries, and state transitions of Multi-Turn Task Runner (`task-runner`).

## Repository Layout

| Path | Responsibility |
| :--- | :--- |
| `plugins/task-runner/` | Self-contained, distributable plugin package for Hermes, Pi Coder, Codex, and Antigravity. |
| `plugins/task-runner/scripts/task_queue.py` | Zero-dependency Python 3.11+ CLI that parses `PLAN.md` files and manages `.task-runner/queue.json`. |
| `plugins/task-runner/skills/to-tickets/SKILL.md` | Skill that slices specs, designs, or conversations into dependency-ordered `### Task N:` blocks. |
| `plugins/task-runner/skills/run-tasks/SKILL.md` | Skill that executes queued tasks one at a time in the current checkout with evidence checks and crash recovery. |
| `plugins/task-runner/extensions/task-runner-pi.ts` | Pi Coder extension exposing the `/task-runner-info` status command. |
| `plugins/task-runner/tests/test_task_queue.py` | End-to-end subprocess unit tests for the queue CLI. |
| `plugins/task-runner/test_plugin_contract.py` | Contract tests validating skill inventory, legacy cleanup, manifest parity, and repository invariants. |
| `scripts/gen_api_docs.py` | Repository-root stdlib AST script that generates Starlight API reference pages from `task_queue.py`. |
| `site/` | Astro Starlight documentation site (strictly outside the distributable plugin directory). |

## Core Runtime Design

### 1. Plan Parser (`parse_plan`)

`task_queue.py` parses Markdown plans containing `### Task N: <title>` headings and optional `**Blocked by:**` lines:
- A line containing `"none"` or `"can start immediately"` (case-insensitive) produces an empty dependency list.
- Any other `**Blocked by:**` line extracts all numeric task IDs into `blocked_by`.
- Tasks begin in `pending` state with `attempts = 0` and `None` metadata fields.

### 2. Atomic State Store (`.task-runner/queue.json`)

Queue state is stored as schema-versioned JSON (`schema_version: 1`) in the target repository's `.task-runner/queue.json` (overrideable via `--state`). Every mutation stamps `updated_at` in UTC ISO-8601 seconds and writes atomically by flushing to `<state>.tmp` and calling `Path.replace()`.

### 3. Single-Active-Task State Machine

```text
pending --[start ID]--> running --[done ID --evidence "..."]--> done
   ^                       |
   |                       +--[fail ID --error "..."]--> failed --[retry ID]--> pending
   |                       |
   +---[recover]-----------+
```

Key invariants enforced by `task_queue.py`:
- **Single-task concurrency:** `start` refuses to launch a task if another task is already `running`.
- **Dependency blocking:** `next` and `start` skip or reject any task whose `blocked_by` IDs are not all `done`.
- **Evidence gate:** `done` requires a non-empty `--evidence` string, preventing unverified completions.
- **Explicit retry:** `fail` moves a running task to `failed` with `last_error`; tasks never retry automatically without `retry <ID>`.
- **Crash recovery:** `recover` resets any `running` task left behind after an interrupted session back to `pending` with a recovery note, while preserving `failed` tasks untouched.

## Runtime vs. Repository Boundary

At runtime, `task-runner:run-tasks` operates strictly inside the active working tree and never creates worktrees, branches, commits, tags, or pushes. Outer repository development (GitHub issues, worktree isolation, fast-forward merges, and semver releases) is governed separately by `AGENTS.md`.
