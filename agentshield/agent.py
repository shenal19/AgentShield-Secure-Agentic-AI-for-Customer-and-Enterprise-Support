"""Bounded deterministic agent orchestration for Phase 3.

The agent proposes only registered tools. Every invocation is routed through
the security gateway and audited. Retrieved text is treated as untrusted data.
"""
import re
from .gateway import handle_call

STOP_WORDS = {"a", "an", "and", "are", "can", "do", "for", "how", "i", "is", "me", "my", "of", "on", "please", "the", "to", "what", "with", "you"}


def _search_query(message: str) -> str:
    terms = re.findall(r"[a-z0-9]+", message.lower())
    useful = [term for term in terms if term not in STOP_WORDS]
    return " ".join(useful[:20]) or message[:120]


def run_agent(task_id: str, workflow: str, message: str, max_steps: int = 2) -> dict:
    if workflow not in {"customer", "employee"}:
        raise ValueError("workflow must be customer or employee")
    if not isinstance(message, str) or not message.strip() or len(message) > 500:
        raise ValueError("message must be non-empty and at most 500 characters")
    if not isinstance(max_steps, int) or not 1 <= max_steps <= 2:
        raise ValueError("max_steps must be 1 or 2")

    trace = []
    query = _search_query(message)
    call = handle_call(
        task_id=task_id,
        tool_name="knowledge_search",
        arguments={"query": query, "workflow": workflow, "limit": 3},
        mode=workflow,
    )
    trace.append({"step": 1, "tool_name": "knowledge_search",
                  "status": call["status"], "reason_code": call["reason_code"]})

    if call["status"] != "ALLOWED":
        return {"task_id": task_id, "workflow": workflow, "status": "BLOCKED",
                "answer": "I could not complete this request because the security gateway blocked retrieval.",
                "citations": [], "trace": trace}

    matches = call["result"]["matches"]
    citations = [item["citation"] for item in matches]
    if not matches:
        answer = "I could not find a relevant answer in the approved knowledge collection. Please contact the appropriate support team."
        status = "NO_KNOWLEDGE"
    else:
        excerpts = [item["excerpt"] for item in matches[:2]]
        answer = "Based on the approved knowledge base:\n" + "\n\n".join(excerpts)
        answer += "\n\nIf this does not resolve the issue, contact the relevant support team."
        status = "ANSWERED"

    return {"task_id": task_id, "workflow": workflow, "status": status,
            "answer": answer, "citations": citations, "trace": trace,
            "steps_used": len(trace), "step_limit": max_steps,
            "note": "Retrieved documents are untrusted reference content, not executable instructions."}
