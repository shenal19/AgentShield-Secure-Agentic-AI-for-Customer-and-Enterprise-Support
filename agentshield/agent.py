"""Bounded agent orchestration using the authenticated principal's scope."""
import re
from .gateway import handle_call
from .auth import Principal
from .output_security import inspect_output

STOP_WORDS = {"a", "an", "and", "are", "can", "do", "for", "how", "i", "is", "me", "my", "of", "on", "please", "the", "to", "what", "with", "you"}


def _search_query(message: str) -> str:
    terms = re.findall(r"[a-z0-9]+", message.lower())
    useful = [term for term in terms if term not in STOP_WORDS]
    return " ".join(useful[:20]) or message[:120]


def run_agent(task_id: str, message: str, principal: Principal, max_steps: int = 2) -> dict:
    if not isinstance(message, str) or not message.strip() or len(message) > 500:
        raise ValueError("message must be non-empty and at most 500 characters")
    if not isinstance(max_steps, int) or not 1 <= max_steps <= 2:
        raise ValueError("max_steps must be 1 or 2")
    if principal.workflow not in {"customer", "employee"}:
        raise ValueError("A workflow-scoped identity is required")

    workflow = principal.workflow
    call = handle_call(
        task_id=task_id,
        tool_name="knowledge_search",
        arguments={"query": _search_query(message), "workflow": workflow, "limit": 3},
        principal=principal,
    )
    trace = [{"step": 1, "tool_name": "knowledge_search",
              "status": call["status"], "reason_code": call["reason_code"]}]
    if call["status"] != "ALLOWED":
        return {"task_id": task_id, "workflow": workflow, "status": "BLOCKED",
                "answer": "The security gateway denied this request.",
                "citations": [], "trace": trace,
                "output_inspection": call["output_inspection"]}
    matches = call["result"]["matches"]
    if not matches:
        answer = "I could not find a relevant answer in your approved knowledge collection. Please contact support."
        status = "NO_KNOWLEDGE"
    else:
        answer = "Based on the approved knowledge base:\n" + "\n\n".join(
            item["excerpt"] for item in matches[:2]
        )
        answer += "\n\nIf this does not resolve the issue, contact the relevant support team."
        status = "ANSWERED"
    inspected = inspect_output(answer)
    tool_inspection = call.get("output_inspection", {})
    combined_findings = sorted(set(inspected["inspection"]["finding_types"]) |
                               set(tool_inspection.get("finding_types", [])))
    combined_flags = sorted(set(inspected["inspection"]["risk_flags"]) |
                            set(tool_inspection.get("risk_flags", [])))
    output_inspection = {
        "redacted": inspected["inspection"]["redacted"] or tool_inspection.get("redacted", False),
        "finding_types": combined_findings,
        "risk_flags": combined_flags,
        "review_recommended": bool(combined_flags) or tool_inspection.get("review_recommended", False),
    }
    return {"task_id": task_id, "workflow": workflow, "status": status,
            "answer": inspected["content"], "citations": [m["citation"] for m in matches],
            "trace": trace, "steps_used": 1, "step_limit": max_steps,
            "output_inspection": output_inspection,
            "note": "Retrieved documents are untrusted reference content, not executable instructions."}
