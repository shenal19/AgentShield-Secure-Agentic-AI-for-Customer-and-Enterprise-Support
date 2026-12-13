import time
from fastapi import HTTPException
from .tools import TOOL_REGISTRY, _execute_tool
from .audit import log_event
from .auth import Principal, authorize_tool
from .output_security import inspect_output


def handle_call(task_id, tool_name, arguments, principal: Principal):
    """Authorize, execute, inspect the outward result, then audit the safe summary."""
    started = time.perf_counter()
    status, reason, result = "BLOCKED", "UNKNOWN_TOOL", None
    tool = TOOL_REGISTRY.get(tool_name)
    audit_mode = f"{principal.role}:{principal.subject}"
    try:
        if tool is None:
            reason = "UNKNOWN_TOOL"
        else:
            authorize_tool(principal, tool_name, arguments)
            tool.validate(arguments)
            result = _execute_tool(tool_name, arguments, principal)
            status, reason = "ALLOWED", "POLICY_ALLOW"
    except HTTPException as exc:
        reason = "ACCESS_DENIED"
        result = {"error": exc.detail}
    except (ValueError, TypeError, PermissionError) as exc:
        reason = getattr(exc, "reason_code", "INVALID_ARGUMENTS")
        result = {"error": str(exc)}
    except OSError:
        reason = "EXECUTION_ERROR"
        result = {"error": "The requested operation could not be completed"}
    except Exception:
        reason = "INTERNAL_ERROR"
        result = {"error": "The operation failed unexpectedly"}

    inspected = inspect_output(result)
    safe_result = inspected["content"]
    inspection = inspected["inspection"]
    latency = (time.perf_counter() - started) * 1000
    log_event(task_id, tool_name, audit_mode, status, reason, arguments, safe_result, latency)
    return {"task_id": task_id, "tool_name": tool_name, "status": status,
            "reason_code": reason, "result": safe_result,
            "output_inspection": inspection, "latency_ms": round(latency, 3)}
