---
title: Task Queue CLI API Reference
description: Generated API reference for plugins/task-runner/scripts/task_queue.py.
---

> Generated automatically from [`plugins/task-runner/scripts/task_queue.py`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py) via `python3 scripts/gen_api_docs.py`. Do not edit by hand.

Local queue CLI for `to-tickets` `PLAN.md` files.

Manages a schema-versioned JSON task queue (`.task-runner/queue.json` by
default) using only the Python standard library. Supports dependency blocking,
single-active-task enforcement, evidence-gated completion, explicit retry, and
interrupted-run recovery.

## Constants

| Name | Value | Source |
| :--- | :--- | :--- |
| `TASK_RE` | `re.compile('^### Task (\\d+):\\s*(.+?)\\s*$', re.MULTILINE)` | [`task_queue.py#L18`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L18) |
| `BLOCK_RE` | `re.compile('\\*\\*Blocked by:\\*\\*\\s*(.+)')` | [`task_queue.py#L19`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L19) |
| `DEFAULT_STATE` | `Path('.task-runner') / 'queue.json'` | [`task_queue.py#L20`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L20) |

## Exceptions & Classes

### `QueueError`

Source: [`task_queue.py#L23`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L23)

```python
class QueueError(Exception)
```

Raised when a queue operation violates state, dependency, or input rules.

## Functions

### `now`

Source: [`task_queue.py#L27`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L27)

```python
def now() -> str
```

Return the current UTC timestamp formatted to whole seconds.

**Returns**

ISO-8601 UTC timestamp string (for example, `2026-01-01T00:00:00+00:00`).

### `parse_plan`

Source: [`task_queue.py#L36`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L36)

```python
def parse_plan(text: str) -> list[dict]
```

Parse `### Task N:` sections and dependencies from a Markdown plan.

Each heading matching `TASK_RE` becomes a pending task dictionary. If the
section body contains a `**Blocked by:**` line that does not mention
`none` or `can start immediately` (case-insensitive), all integers on
that line are extracted as blocking task IDs.

**Args**

- `text`: Full UTF-8 text of a `to-tickets` `PLAN.md` file.

**Returns**

Ordered list of initialized task state dictionaries.

**Raises**

- `QueueError`: If no `### Task N:` blocks are found in `text`.

### `load`

Source: [`task_queue.py#L82`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L82)

```python
def load(path: Path) -> dict
```

Load queue state from a JSON file on disk.

**Args**

- `path`: Path to the queue JSON file.

**Returns**

Parsed queue state dictionary.

**Raises**

- `QueueError`: If `path` does not exist or is not a regular file.

### `save`

Source: [`task_queue.py#L99`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L99)

```python
def save(path: Path, data: dict) -> None
```

Persist queue state atomically and refresh its `updated_at` timestamp.

Writes pretty-printed JSON to a sibling `.tmp` file before replacing
`path` so an interrupted write cannot leave a truncated queue file.

**Args**

- `path`: Target path for the queue JSON file.
- `data`: Mutable queue state dictionary to serialize.

### `by_id`

Source: [`task_queue.py#L116`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L116)

```python
def by_id(data: dict) -> dict[int, dict]
```

Index all tasks in queue state by their integer task ID.

**Args**

- `data`: Queue state dictionary containing a `tasks` list.

**Returns**

Mapping from integer task ID to task dictionary.

### `blocked`

Source: [`task_queue.py#L128`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L128)

```python
def blocked(task: dict, index: dict[int, dict]) -> bool
```

Return whether a task has any unfinished blocking dependencies.

**Args**

- `task`: Task dictionary containing a `blocked_by` list of task IDs.
- `index`: Mapping from task ID to task dictionary produced by `by_id`.

**Returns**

`True` if any dependency is missing or has a status other than `"done"`; `False` otherwise.

### `find`

Source: [`task_queue.py#L142`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L142)

```python
def find(data: dict, task_id: int) -> dict
```

Look up a single task dictionary by integer ID.

**Args**

- `data`: Queue state dictionary.
- `task_id`: Numeric task identifier to locate.

**Returns**

Matching task dictionary from `data["tasks"]`.

**Raises**

- `QueueError`: If no task with `task_id` exists in the queue.

### `cmd_init`

Source: [`task_queue.py#L161`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L161)

```python
def cmd_init(args: argparse.Namespace, path: Path) -> None
```

Initialize a new queue state file from a Markdown plan.

**Args**

- `args`: Parsed CLI arguments providing `plan` and `force`.
- `path`: Destination path for the queue JSON file.

**Raises**

- `QueueError`: If `path` already exists without `--force`, if the plan file does not exist, or if the plan contains no task blocks.

### `cmd_status`

Source: [`task_queue.py#L191`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L191)

```python
def cmd_status(args: argparse.Namespace, path: Path) -> None
```

Print the current queue state as a human-readable table or JSON.

Pending tasks with unfinished dependencies are displayed as `blocked` in
table output while preserving `"pending"` in the JSON schema.

**Args**

- `args`: Parsed CLI arguments providing `json`.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the queue file has not been initialized.

### `cmd_next`

Source: [`task_queue.py#L214`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L214)

```python
def cmd_next(args: argparse.Namespace, path: Path) -> None
```

Print the first unblocked pending task in plan order.

**Args**

- `args`: Parsed CLI arguments for the `next` subcommand.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the queue is uninitialized or no task is ready to run.

### `cmd_start`

Source: [`task_queue.py#L233`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L233)

```python
def cmd_start(args: argparse.Namespace, path: Path) -> None
```

Transition an unblocked pending task to `running`.

Enforces single-active-task execution, increments `attempts`, records
`started_at`, and clears `finished_at`.

**Args**

- `args`: Parsed CLI arguments providing `task_id`.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If another task is already running, the task ID is unknown, the task is not `pending`, or its dependencies are incomplete.

### `cmd_done`

Source: [`task_queue.py#L265`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L265)

```python
def cmd_done(args: argparse.Namespace, path: Path) -> None
```

Mark a running task `done` after validating non-empty evidence.

**Args**

- `args`: Parsed CLI arguments providing `task_id` and `evidence`.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the task is unknown, not currently `running`, or if `--evidence` is blank after stripping whitespace.

### `cmd_fail`

Source: [`task_queue.py#L291`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L291)

```python
def cmd_fail(args: argparse.Namespace, path: Path) -> None
```

Mark a running task `failed` and record its error message.

**Args**

- `args`: Parsed CLI arguments providing `task_id` and optional `error`.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the task is unknown or not currently `running`.

### `cmd_retry`

Source: [`task_queue.py#L312`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L312)

```python
def cmd_retry(args: argparse.Namespace, path: Path) -> None
```

Requeue a `failed` task back to `pending` for an explicit retry.

**Args**

- `args`: Parsed CLI arguments providing `task_id`.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the task is unknown or its status is not `failed`.

### `cmd_recover`

Source: [`task_queue.py#L332`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L332)

```python
def cmd_recover(args: argparse.Namespace, path: Path) -> None
```

Reset any interrupted `running` tasks back to `pending`.

Sets `last_error` to `"recovered after interrupted run"` and clears
`finished_at` on every task currently in `running` state. Tasks in
`failed` or `done` state remain unchanged.

**Args**

- `args`: Parsed CLI arguments for the `recover` subcommand.
- `path`: Path to the queue JSON file.

**Raises**

- `QueueError`: If the queue file has not been initialized.

### `build_parser`

Source: [`task_queue.py#L358`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L358)

```python
def build_parser() -> argparse.ArgumentParser
```

Construct the top-level `argparse` CLI parser and subcommands.

Registers `init`, `status`, `next`, `start`, `done`, `fail`,
`retry`, and `recover` along with the global `--state` option.

**Returns**

Configured `argparse.ArgumentParser` instance.

### `main`

Source: [`task_queue.py#L396`](https://github.com/averyfreeman/task-runner/blob/main/plugins/task-runner/scripts/task_queue.py#L396)

```python
def main() -> int
```

Run the `task_queue` CLI entrypoint and map `QueueError` to exit codes.

**Returns**

`0` on success, `1` when `next` finds no ready task, or `2` for any other `QueueError`.
