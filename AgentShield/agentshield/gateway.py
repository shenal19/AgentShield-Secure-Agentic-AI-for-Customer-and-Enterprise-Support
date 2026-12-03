import time
from .tools import TOOL_REGISTRY, execute_tool
from .audit import log_event

def handle_call(task_id, tool_name, arguments, mode="demo"):
    started = time.perf_counter()
    status, reason, result = "BLOCKED", "UNKNOWN_TOOL", None
    tool = TOOL_REGISTRY.get(tool_name)
    if tool is None:
        reason = "UNKNOWN_TOOL"
    else:
        try:
            tool.validate(arguments)
            result = execute_tool(tool_name, arguments)
            status, reason = "ALLOWED", "POLICY_ALLOW"
        except (ValueError, TypeError, PermissionError) as exc:
            reason = getattr(exc, "reason_code", "INVALID_ARGUMENTS")
            result = {"error": str(exc)}
    latency = (time.perf_counter() - started) * 1000
    log_event(task_id, tool_name, mode, status, reason, arguments, result, latency)
    return {"task_id": task_id, "tool_name": tool_name, "status": status,
            "reason_code": reason, "result": result, "latency_ms": round(latency, 3)}
