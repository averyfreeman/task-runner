# Agent Directives (`task-runner`)

Project-wide conventions for coding agents working in this repository.

## Core Architecture & Vocabulary
- Canonical plugin documentation lives in [README.md](README.md) and [plugins/task-runner/README.md](plugins/task-runner/README.md).
- Formal feature specifications live in `specs/`.
- The distributable plugin lives under `plugins/task-runner/` with two user-facing skills (`to-tickets` and `run-tasks`) and the stdlib-only queue CLI `plugins/task-runner/scripts/task_queue.py`.
- **Plugin behavior vs. repository workflow:** At runtime, `task-runner:run-tasks` operates strictly in whichever checkout it is invoked in using `.task-runner/queue.json` and never itself creates worktrees, branches, commits, or pushes. When developing `task-runner` itself, contributors wrap `run-tasks` inside the outer repository workflow below.

## Toolchain & Verification Gates
- Keep `scripts/task_queue.py` and its unit tests stdlib-only Python 3.11+.
- Never reintroduce legacy `long-running-tasks` paths or MCP server files (`test_plugin_contract.py` enforces their absence).
- Before claiming any task complete, run and confirm zero errors:
  ```bash
  cd plugins/task-runner && /opt/homebrew/bin/python3 -m unittest discover -s tests -v && /opt/homebrew/bin/python3 -m unittest -v test_plugin_contract && hermes plugins validate . && agy plugin validate .
  ```

## Mandatory Task, Worktree, Merge & Semver Release Workflow
All feature work, skill/script changes, governance updates, and bug fixes in this repository MUST follow this workflow:
1. **Plan & Ticket (`/task-runner:to-tickets`):** Slice approved work into dependency-ordered vertical-slice tasks in `specs/<NNN>-<slug>/tasks.md` (`### Task N:` blocks) and publish matching GitHub issues (`gh issue create`) in dependency order for a complete public audit trail.
2. **Isolate (Git Worktree):** Create a dedicated git worktree and branch before editing code:
   ```bash
   git worktree add .worktrees/feat-<slug> -b feat/<slug>
   ```
3. **Execute (`/task-runner:run-tasks`):** Initialize and execute the queue task-by-task inside the worktree using `task_queue.py` with TDD verification (`cd plugins/task-runner && /opt/homebrew/bin/python3 -m unittest discover -s tests -v && /opt/homebrew/bin/python3 -m unittest -v test_plugin_contract && hermes plugins validate . && agy plugin validate .`) and atomic commits per task.
4. **Merge & Clean Up:** Once all tasks and verification gates pass, fast-forward merge the feature branch back into `main` and remove the temporary worktree and feature branch.
5. **Release Tagging (Conventional Semver):** Tag releases on `main` using annotated conventional semver (`vMAJOR.MINOR.PATCH` — `PATCH` for bugfixes/small polish, `MINOR` for new features):
   ```bash
   git tag -a vX.Y.Z -m "Release vX.Y.Z: <concise summary>"
   git push origin main --tags
   ```
6. **Close Audit Trail:** Close all corresponding GitHub issues referencing the merged commit and release tag.
