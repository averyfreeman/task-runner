# Task-Runner Standardized Workflow Directives (`v0.5.2`) Tasks

> **For agentic workers:** Use `task-runner:run-tasks` to implement this plan task-by-task.

**Goal:** Standardize `task-runner` on the fleet-wide `AGENTS.md`, `.gitignore`, and `specs/` workflow, add contract assertions, and release `v0.5.2`.
**Spec:** [specs/001-standardized-workflow-directives/spec.md](./spec.md) (GitHub Issues `#1`–`#2`)

---

### Task 1: Standardize `AGENTS.md`, `.gitignore`, and workflow spec

**Blocked by:** None (can start immediately)
**GitHub Issue:** #1

- [x] **Step 1: Update `AGENTS.md` clearly distinguishing `run-tasks` runtime behavior from outer repo workflow**
- [x] **Step 2: Add `.worktrees/` and `.task-runner/` to `.gitignore`**
- [x] **Step 3: Create `specs/001-standardized-workflow-directives/{spec.md,tasks.md}`**
- [x] **Step 4: Run verification and commit atomically referencing `#1`**

---

### Task 2: Add workflow contract test, bump `task-runner` to `v0.5.2`, and verify

**Blocked by:** Task 1
**GitHub Issue:** #2

- [x] **Step 1: Add contract test assertions in `plugins/task-runner/test_plugin_contract.py`**
- [x] **Step 2: Bump `0.5.1` -> `0.5.2` across manifests, Pi shim, READMEs, and `.agents/plugins/marketplace.json`**
- [x] **Step 3: Run full verification (`test_task_queue`, `test_plugin_contract`, `hermes`, `agy`) and commit atomically referencing `#2`**
