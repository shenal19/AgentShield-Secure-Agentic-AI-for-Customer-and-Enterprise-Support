"""Environment-backed bearer authentication for the AgentShield PoC."""
import hmac
import os
from dataclasses import dataclass
from typing import Literal
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

Role = Literal["customer", "employee", "admin"]
bearer = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class Principal:
    subject: str
    role: Role
    workflow: Literal["customer", "employee"] | None
    scopes: frozenset[str]

TOKEN_ENV = {
    "customer": "AGENTSHIELD_CUSTOMER_TOKEN",
    "employee": "AGENTSHIELD_EMPLOYEE_TOKEN",
    "admin": "AGENTSHIELD_ADMIN_TOKEN",
}


def authenticate_token(token: str | None) -> Principal:
    if not token:
        raise HTTPException(status_code=401, detail="Bearer token required", headers={"WWW-Authenticate": "Bearer"})
    for role, env_name in TOKEN_ENV.items():
        expected = os.getenv(env_name, "")
        if expected and hmac.compare_digest(token, expected):
            if role == "customer":
                return Principal("demo-customer-001", "customer", "customer", frozenset({"knowledge:customer", "agent:run"}))
            if role == "employee":
                return Principal("demo-employee-001", "employee", "employee", frozenset({"knowledge:employee", "agent:run", "service:read", "vpn:diagnose", "access:request"}))
            return Principal("demo-admin-001", "admin", None, frozenset({"*"}))
    raise HTTPException(status_code=401, detail="Invalid bearer token", headers={"WWW-Authenticate": "Bearer"})


def get_current_principal(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Principal:
    return authenticate_token(credentials.credentials if credentials else None)


def require_admin(principal: Principal = Depends(get_current_principal)) -> Principal:
    if principal.role != "admin":
        raise HTTPException(status_code=403, detail="Administrator role required")
    return principal


def authorize_tool(principal: Principal, tool_name: str, arguments: dict) -> None:
    """Default-deny authorization; approval decisions are not executable tools."""
    if principal.role == "admin":
        return
    if tool_name == "knowledge_search":
        if arguments.get("workflow") != principal.workflow:
            raise HTTPException(status_code=403, detail="Cross-workflow knowledge access denied")
        if f"knowledge:{principal.workflow}" not in principal.scopes:
            raise HTTPException(status_code=403, detail="Required knowledge scope is missing")
        return
    employee_tools = {
        "service_status": "service:read",
        "vpn_diagnose": "vpn:diagnose",
        "access_request_draft": "access:request",
    }
    required = employee_tools.get(tool_name)
    if principal.role == "employee" and required and required in principal.scopes:
        return
    raise HTTPException(status_code=403, detail="Tool is not permitted for this role")
