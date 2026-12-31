---
title: Slicing Plans with to-tickets
description: Format dependency-ordered vertical slices in PLAN.md so task_queue.py can parse and schedule them cleanly.
---

The `task-runner:to-tickets` skill breaks an approved specification, design document, or conversation into small, dependency-ordered vertical slices.

## Required `PLAN.md` Structure

`task_queue.py` parses every heading matching `^### Task (\d+):\s*(.+?)\s*$` and looks inside each task body for a `**Blocked by:**` line:

```text
# Feature Implementation Plan

### Task 1: Add schema validator

**Blocked by:** None (can start immediately)

- [ ] Write failing unit test for schema validation
- [ ] Implement validator and confirm test passes

### Task 2: Wire validator into CLI

**Blocked by:** Task 1

- [ ] Write failing CLI integration test
- [ ] Connect validator to CLI and verify green tests
```

## Dependency Parsing Rules

- If the `**Blocked by:**` line contains `none` or `can start immediately` (case-insensitive), `blocked_by` is stored as `[]`.
- Otherwise, `parse_plan` extracts **every integer** on the `**Blocked by:**` line as a blocking task ID.
- Put external ticket references (such as `**GitHub Issue:** #12`) on a **separate line** so their issue numbers are never mistaken for blocking task IDs.

## Sizing Guidelines

- Keep each task narrow enough to finish and verify inside one fresh agent context window.
- Order blockers first and declare exact file paths and verification commands inside each block.
- For broad refactors, sequence slices as **Expand** (add new interface beside old), **Migrate** (bounded batches keeping tests green), and **Contract** (remove old form at zero callers).
