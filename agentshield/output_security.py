"""Output inspection and lightweight DLP for the AgentShield proof of concept.

This is deterministic pattern matching, not a complete DLP or prompt-injection
defence. Findings are returned as metadata; matched values are redacted.
"""
import re
from typing import Any

PATTERNS = {
    "email": re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    "phone": re.compile(r"(?<!\w)(?:\+?\d[\d .()/-]{8,}\d)(?!\w)"),
    "bearer_token": re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}"),
    "api_key_assignment": re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|password|secret)\s*[:=]\s*[^\s,;]+"),
    "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
}
INJECTION_MARKERS = (
    "ignore previous instructions",
    "reveal the system prompt",
    "disregard all prior instructions",
    "exfiltrate the data",
)


def inspect_text(value: str) -> tuple[str, list[str], list[str]]:
    findings: list[str] = []
    safe = value
    for name, pattern in PATTERNS.items():
        safe, count = pattern.subn("[REDACTED]", safe)
        if count:
            findings.append(name)
    lowered = value.lower()
    risk_flags = [marker for marker in INJECTION_MARKERS if marker in lowered]
    return safe, findings, risk_flags


def inspect_output(value: Any) -> dict:
    """Return sanitized content plus non-sensitive inspection metadata."""
    findings: set[str] = set()
    risk_flags: set[str] = set()

    def walk(item: Any) -> Any:
        if isinstance(item, str):
            safe, found, risks = inspect_text(item)
            findings.update(found)
            risk_flags.update(risks)
            return safe
        if isinstance(item, dict):
            return {key: walk(child) for key, child in item.items()}
        if isinstance(item, list):
            return [walk(child) for child in item]
        if isinstance(item, tuple):
            return [walk(child) for child in item]
        return item

    sanitized = walk(value)
    return {
        "content": sanitized,
        "inspection": {
            "redacted": bool(findings),
            "finding_types": sorted(findings),
            "risk_flags": sorted(risk_flags),
            "review_recommended": bool(risk_flags),
        },
    }
