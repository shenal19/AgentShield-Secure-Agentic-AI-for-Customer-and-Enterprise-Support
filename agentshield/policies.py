"""Centralized role and workflow policy helpers."""
from .auth import Principal


def allowed_workflow(principal: Principal) -> str:
    if principal.role == "admin":
        raise ValueError("Admin must explicitly select a workflow in an admin-only operation")
    if principal.workflow not in {"customer", "employee"}:
        raise PermissionError("Principal has no workflow scope")
    return principal.workflow
