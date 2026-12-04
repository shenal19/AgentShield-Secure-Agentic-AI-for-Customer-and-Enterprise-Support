"""Environment-backed bearer authentication for the AgentShield PoC.

Production deployments should replace static demo tokens with an enterprise
identity provider. Tokens are never accepted from query parameters or bodies.
"""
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


# Explicitly configured secrets only: there are no hard-coded default credentials.
TOKEN_ENV = {
    "customer": "AGENTSHIELD_CUSTOMER_TOKEN",
    "employee": "AGENTSHIELD_EMPLOYEE_TOKEN",
    "admin": "AGENTSHIELD_ADMIN_TOKEN",
}


def authenticate_token(token: str | None) -> Principal:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Bearer token required",
                            headers={"WWW-Authenticate": "Bearer"})
    for role, env_name in TOKEN_ENV.items():
        expected = os.getenv(env_name, "")
        if expected and hmac.compare_digest(token, expected):
            if role == "customer":
                return Principal("demo-customer-001", "customer", "customer",
                                 frozenset({"knowledge:customer", "agent:run"}))
            if role == "employee":
                return Principal("demo-employee-001", "employee", "employee",
                                 frozenset({"knowledge:employee", "agent:run"}))
            return Principal("demo-admin-001", "admin", None,
                             frozenset({"*"}))
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid bearer token",
                        headers={"WWW-Authenticate": "Bearer"})


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> Principal:
    return authenticate_token(credentials.credentials if credentials else None)


def require_admin(principal: Principal = Depends(get_current_principal)) -> Principal:
    if principal.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Administrator role required")
    return principal


def authorize_tool(principal: Principal, tool_name: str, arguments: dict) -> None:
    """Default-deny tool authorization, independent of agent/model decisions."""
    if principal.role == "admin":
        return
    if tool_name == "knowledge_search":
        requested_workflow = arguments.get("workflow")
        if requested_workflow != principal.workflow:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Cross-workflow knowledge access denied")
        required = f"knowledge:{principal.workflow}"
        if required not in principal.scopes:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Required knowledge scope is missing")
        return
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                        detail="Tool is not permitted for this role")
