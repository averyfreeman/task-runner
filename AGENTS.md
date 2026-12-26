# Agent instructions

Read [README.md](./README.md) and the plugin documentation at [plugins/task-runner/README.md](./plugins/task-runner/README.md).

- The distributable plugin lives under `plugins/task-runner/`. Skills are `to-tickets` and `run-tasks`.
- `run-tasks` operates in the current checkout with a local `.task-runner/queue.json`; it does not create worktrees, branches, commits, or pushes.
- Do not reintroduce legacy long-running-runner paths or MCP server files (the plugin contract test asserts they stay absent).

## Verification

```bash
cd plugins/task-runner
/opt/homebrew/bin/python3 -m unittest discover -s tests -v
/opt/homebrew/bin/python3 -m unittest -v test_plugin_contract
```
