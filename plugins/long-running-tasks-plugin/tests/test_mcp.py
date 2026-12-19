import asyncio

from long_running_tasks.mcp_server import TOOL_DEFINITIONS, list_tools


def attribute(obj, camel, snake):
    return getattr(obj, camel) if hasattr(obj, camel) else getattr(obj, snake)


def test_tool_schemas_are_discoverable_and_bounded():
    names = {tool.name for tool in TOOL_DEFINITIONS}
    assert names == {"start_run", "get_run_status", "list_runs", "get_run_logs", "resume_run", "cancel_run", "recover_run"}
    for tool in TOOL_DEFINITIONS:
        assert len(tool.description) >= 30
        assert "Use" in tool.description
        schema = attribute(tool, "inputSchema", "input_schema")
        assert schema["type"] == "object"
        for definition in schema.get("properties", {}).values():
            assert definition.get("description")
    listed = asyncio.run(list_tools())
    assert {tool.name for tool in listed} == names


def test_tool_annotations_distinguish_reads_and_mutations():
    tools = {tool.name: tool for tool in TOOL_DEFINITIONS}
    for name in {"get_run_status", "list_runs", "get_run_logs"}:
        annotations = tools[name].annotations
        assert attribute(annotations, "readOnlyHint", "read_only_hint") is True
        assert attribute(annotations, "destructiveHint", "destructive_hint") is False
    for name in {"start_run", "resume_run", "recover_run"}:
        annotations = tools[name].annotations
        assert attribute(annotations, "readOnlyHint", "read_only_hint") is False
        assert attribute(annotations, "destructiveHint", "destructive_hint") is False
    annotations = tools["cancel_run"].annotations
    assert attribute(annotations, "readOnlyHint", "read_only_hint") is False
    assert attribute(annotations, "destructiveHint", "destructive_hint") is True
