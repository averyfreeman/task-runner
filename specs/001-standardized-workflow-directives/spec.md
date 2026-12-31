# Specification 001: Standardized Workflow Directives & Contract Verification (`v0.5.2`)

## Overview

Adopt the standardized project-wide `AGENTS.md` structure, `.gitignore` hygiene (`.worktrees/`, `.task-runner/`), and lightweight `specs/<NNN>-<slug>/{spec.md,tasks.md}` convention in `task-runner`, while preserving the clear boundary between `run-tasks`'s worktree-free runtime behavior and the outer repository release workflow.

## Functional Requirements

- **FR-1 (`AGENTS.md` Standardization):** Provide `## Core Architecture & Vocabulary`, `## Toolchain & Verification Gates`, and `## Mandatory Task, Worktree, Merge & Semver Release Workflow` in `AGENTS.md`, explicitly distinguishing `run-tasks`'s worktree-free runtime scope from outer repo development.
- **FR-2 (`.gitignore` Hygiene):** Ignore `.worktrees/` and `.task-runner/` at the repository root.
- **FR-3 (Contract Test & `v0.5.2` Version Parity):** Verify standardized repo workflow artifacts and keep version `0.5.2` consistent across `plugins/task-runner/{plugin.json,.codex-plugin/plugin.json,package.json,extensions/task-runner-pi.ts,README.md}`, `README.md`, and `.agents/plugins/marketplace.json`.

## Acceptance Criteria

- `cd plugins/task-runner && /opt/homebrew/bin/python3 -m unittest discover -s tests -v && /opt/homebrew/bin/python3 -m unittest -v test_plugin_contract && hermes plugins validate . && agy plugin validate .` exits `0`.
