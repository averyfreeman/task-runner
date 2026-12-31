---
title: Core Architecture Blueprint
description: Component boundaries, state machine invariants, and runtime vs. repository separation in task-runner.
---

This page mirrors [`docs/blueprints/README.md`](https://github.com/averyfreeman/task-runner/blob/main/docs/blueprints/README.md) and outlines how Multi-Turn Task Runner stays portable, zero-dependency, and safe across coding harnesses.

## Repository Layout

| Path | Responsibility |
| :--- | :--- |
| `plugins/task-runner/` | Self-contained distributable plugin package for Hermes, Pi Coder, Codex, and Antigravity. |
| `plugins/task-runner/scripts/task_queue.py` | Zero-dependency Python 3.11+ CLI managing `.task-runner/queue.json`. |
| `plugins/task-runner/skills/to-tickets/SKILL.md` | Skill for slicing specs into dependency-ordered `### Task N:` blocks. |
| `plugins/task-runner/skills/run-tasks/SKILL.md` | Skill for executing queued tasks one at a time in the current checkout. |
| `plugins/task-runner/extensions/task-runner-pi.ts` | Pi Coder extension providing `/task-runner-info`. |
| `scripts/gen_api_docs.py` | Repository-root stdlib AST script generating the API reference page. |
| `site/` | Astro Starlight documentation site (kept outside the distributable plugin tree). |

## Queue State Machine

```text
pending --[start ID]--> running --[done ID --evidence "..."]--> done
   ^                       |
   |                       +--[fail ID --error "..."]--> failed --[retry ID]--> pending
   |                       |
   +---[recover]-----------+
```

### Enforced Invariants

1. **Atomic Persistence:** `save()` stamps `updated_at` in UTC ISO-8601 seconds, writes to `<state>.tmp`, and atomically swaps via `Path.replace()`.
2. **Single Active Task:** `cmd_start()` rejects any start attempt if another task is already `running`.
3. **Strict Blocking:** `blocked()` checks that every ID in `task["blocked_by"]` exists in the index with status `"done"`.
4. **Evidence Gate:** `cmd_done()` strips whitespace from `--evidence` and rejects empty strings.
5. **Runtime Isolation:** `run-tasks` never touches git branches, worktrees, commits, or remotes; outer repository contributors wrap `run-tasks` inside worktree and semver release gates defined in `AGENTS.md`.
