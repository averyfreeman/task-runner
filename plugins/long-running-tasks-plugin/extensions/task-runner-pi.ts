interface PiCommandContext {
  ui: {
    notify(message: string, level?: "info" | "warning" | "error"): void;
  };
}

interface PiExtensionAPI {
  registerCommand(
    name: string,
    options: {
      description: string;
      handler: (args: string, ctx: PiCommandContext) => Promise<void> | void;
    },
  ): void;
}

export default function (pi: PiExtensionAPI) {
  pi.registerCommand("task-runner-info", {
    description: "Show Multi-Turn Task Runner plugin status and MCP setup",
    handler: async (_args, ctx) => {
      ctx.ui.notify(
        "Multi-Turn Task Runner (v0.3.0) active. Register MCP with: pi mcp add task-runner --cwd <plugin-root> -- uv run --locked --project <plugin-root> python -m long_running_tasks.mcp_server",
        "info",
      );
    },
  });
}
