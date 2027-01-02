/**
 * Context passed to Pi Coder command handlers registered by this extension.
 */
interface PiCommandContext {
  /** UI notification surface provided by the Pi Coder host. */
  ui: {
    /**
     * Display a transient notification banner in the Pi Coder interface.
     *
     * @param message - Text content shown to the user.
     * @param level - Optional severity level for styling the notification.
     */
    notify(message: string, level?: "info" | "warning" | "error"): void;
  };
}

/**
 * Subset of the Pi Coder extension API used by Multi-Turn Task Runner.
 */
interface PiExtensionAPI {
  /**
   * Register a slash command with the Pi Coder runtime.
   *
   * @param name - Command identifier without a leading slash.
   * @param options - Command description and async or sync handler callback.
   */
  registerCommand(
    name: string,
    options: {
      description: string;
      handler: (args: string, ctx: PiCommandContext) => Promise<void> | void;
    },
  ): void;
}

/**
 * Register the Multi-Turn Task Runner extension commands in Pi Coder.
 *
 * Exposes `/task-runner-info` to report the active plugin version, bundled
 * skills (`to-tickets`, `run-tasks`), and local queue CLI path.
 *
 * @param pi - Pi Coder extension API instance provided at load time.
 */
export default function (pi: PiExtensionAPI) {
  pi.registerCommand("task-runner-info", {
    description: "Show Multi-Turn Task Runner plugin status and queue setup",
    handler: async (_args, ctx) => {
      ctx.ui.notify(
        "Multi-Turn Task Runner (v0.6.1) active: 2 skills (to-tickets, run-tasks). Queue with python3 scripts/task_queue.py.",
        "info",
      );
    },
  });
}
