# Multi-Turn Task Runner (`task-runner`)

![Multi-Turn Task Runner hero](assets/hero.png)

Multi-Turn Task Runner (`v0.4.0`) is a multi-harness agent plugin for **Hermes Agent**, **Pi Coder (`pi`)**, **OpenAI Codex CLI (`codex`)**, and **Antigravity CLI (`agy`) / Antigravity IDE**. It executes explicit `TASK.md` and `PLAN.md` specifications as isolated, verifiable, recoverable Git worktree slices via a locked Python stdio MCP server compatible with MCP 1.x and 2.x.

## Supported Harnesses

| Priority | Harness | Installation |
| :--- | :--- | :--- |
| **1** | **Hermes Agent** | Symlink `~/.hermes/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/long-running-tasks-plugin` and run `hermes plugins enable task-runner` (native Agent Plugins v1 `plugin.json` + `mcp.json`) |
| **2** | **Pi Coder (`pi`)** | `pi install $HOME/.agents/plugins/task-runner/plugins/long-running-tasks-plugin` + `pi mcp add task-runner --cwd "$HOME/.agents/plugins/task-runner/plugins/long-running-tasks-plugin" -- uv run --locked --project "$HOME/.agents/plugins/task-runner/plugins/long-running-tasks-plugin" python -m long_running_tasks.mcp_server` |
| **3** | **Codex CLI (`codex`)** | Register via [Governor](https://github.com/averyfreeman/plugin-governor) or `codex plugin marketplace add` |
| **4** | **Antigravity CLI (`agy`) & IDE** | Symlink `~/.gemini/config/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/long-running-tasks-plugin` and run `agy plugin enable task-runner` |

See the [plugin README](plugins/long-running-tasks-plugin/README.md) for
preparation, MCP and CLI examples, approval modes, testing, and recovery.

Created and maintained by Avery Freeman. Released under the [MIT License](LICENSE).

Repository: [github.com/averyfreeman/task-runner](https://github.com/averyfreeman/task-runner)
