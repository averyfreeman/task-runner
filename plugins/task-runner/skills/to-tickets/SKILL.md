---
name: to-tickets
description: Slice a spec, design, or conversation into dependency-ordered vertical-slice tickets or an executable TDD plan (PLAN.md with ### Task N: blocks for task-runner:run-tasks and other plan executors).
---

# To Tickets

## Overview

Break a spec, design, or conversation into tracer-bullet vertical slices. Each slice declares dependencies, exact interfaces, and TDD verification steps.

## Process

### 1. Gather context and explore the codebase

Read the active spec (.specify/, specs/, ADR, or conversation). Inspect touched modules so titles, file paths, and signatures match CONTEXT.md (GLOSSARY.md) vocabulary and respect docs/adr/. Look for prefactoring opportunities ("Make the change easy, then make the easy change").

### 2. Draft vertical slices

- Each slice cuts a narrow, complete path through relevant layers and ends with an independent test cycle.
- Size each slice to fit comfortably in one fresh subagent context window.
- Declare blocking edges (Blocked by) and interface contracts (Consumes / Produces).
- **Wide refactors (expand-contract):** Sequence broad mechanical changes as: (1) Expand (add new interface beside old), (2) Migrate (bounded batches keeping tests green), (3) Contract (remove old form at zero callers).
### 3. Confirm breakdown

Present the numbered breakdown (Title, Blocked by, Files, What it delivers / verifies). Ask if granularity and dependencies look right and adjust if needed. Inside an autonomous bbq ship or bbq extend pipeline with an approved spec, write the plan directly for handoff.

### 4. Write the output

#### Executable TDD Plan (PLAN.md or specs/<feature>/tasks.md)

Use when tasks run through `task-runner:run-tasks`, `subagent-driven-development` (scripts/task-brief), or `executing-plans` (scripts/task-start and scripts/task-done). All parse `### Task N:` headings directly.

```
# <Feature Name> Implementation Plan

> **For agentic workers:** Use `task-runner:run-tasks` to implement this plan task-by-task.

**Goal:** <One sentence describing what this builds>
**Spec:** <Path to spec or ADR>

## Global Constraints
- <Project-wide constraints, version floors, naming rules>

## Review Focus
- <Top edge cases or failure modes to verify during review>

---

### Task 1: <Vertical Slice Title>

**Blocked by:** None (can start immediately)

**Files:**
- Create: `exact/path/to/file`
- Modify: `exact/path/to/existing`
- Test: `exact/path/to/test`

**Interfaces:**
- Consumes: <exact signatures from existing modules or earlier tasks>
- Produces: <exact function/type signatures later tasks rely on>

- [ ] **Step 1: Write the failing test**
- [ ] **Step 2: Run test to verify it fails for the expected reason**
- [ ] **Step 3: Implement minimal code to make the test pass**
- [ ] **Step 4: Run test to verify it passes**
- [ ] **Step 5: Commit**
```

#### Tracker Tickets (.scratch/<feature-slug>/issues/<NN>-<slug>.md or Issue Tracker)

Use when you break a multi-session epic into GitHub, Linear, or local .scratch/ files.

##### Local files

Write one file per ticket under .scratch/<feature-slug>/issues/<NN>-<slug>.md, numbered from 01 blockers-first:

```
# <NN>: <Ticket title>

**What to build:** <end-to-end user-observable behavior>
**Blocked by:** <blocking ticket numbers/titles, or "None (can start immediately)">
**Status:** ready-for-agent

- [ ] Acceptance criterion 1
- [ ] Acceptance criterion 2
```

- **Issue tracker (GitHub / Linear):** Publish one issue per ticket in dependency order (blockers first) with native blocking links and acceptance criteria.
### 5. Execution handoff

1. Run `task-runner:run-tasks` in the current checkout. Do not require `TASK.md` or `T001` IDs.
2. Use `using-git-worktrees` only when the user asks for branch plus PR isolation or parallel work. Worktree isolation is not part of the default queue flow.
