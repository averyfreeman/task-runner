# Multi-Turn Task Runner (`task-runner`)

![Multi-Turn Task Runner hero](assets/hero.png)

Multi-Turn Task Runner (`v0.5.0`) is a plugin for **Hermes Agent**, **Pi Coder (`pi`)**, **OpenAI Codex CLI (`codex`)**, and **Antigravity CLI (`agy`) / Antigravity IDE**. It slices approved specs into a `PLAN.md` and runs queued tasks one at a time in the current checkout.

## Supported Harnesses

| Priority | Harness | Installation |
| :--- | :--- | :--- |
| **1** | **Hermes Agent** | Symlink `~/.hermes/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `hermes plugins enable task-runner` |
| **2** | **Pi Coder (`pi`)** | `pi install $HOME/.agents/plugins/task-runner/plugins/task-runner` |
| **3** | **Codex CLI (`codex`)** | Register via [Governor](https://github.com/averyfreeman/plugin-governor) or `codex plugin marketplace add` |
| **4** | **Antigravity CLI (`agy`) & IDE** | Symlink `~/.gemini/config/plugins/task-runner -> $HOME/.agents/plugins/task-runner/plugins/task-runner` and run `agy plugin enable task-runner` |

See the [plugin README](plugins/task-runner/README.md) for queue commands, recovery, and development checks.

Created and maintained by Avery Freeman. Released under the [MIT License](LICENSE).

Repository: [github.com/averyfreeman/task-runner](https://github.com/averyfreeman/task-runner)
