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
    description: "Show Multi-Turn Task Runner plugin status and queue setup",
    handler: async (_args, ctx) => {
      ctx.ui.notify(
        "Multi-Turn Task Runner (v0.5.1) active: 2 skills (to-tickets, run-tasks). Queue with python3 scripts/task_queue.py.",
        "info",
      );
    },
  });
}
