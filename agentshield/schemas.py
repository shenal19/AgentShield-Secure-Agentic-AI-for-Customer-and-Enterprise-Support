from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

class ToolCallRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str = Field(min_length=1, max_length=80)
    tool_name: str = Field(min_length=1, max_length=80)
    arguments: dict[str, Any] = Field(default_factory=dict)

class AgentRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str = Field(min_length=1, max_length=80)
    message: str = Field(min_length=1, max_length=500)
    max_steps: int = Field(default=2, ge=1, le=2)

class AccessRequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resource: Literal["hr-portal", "analytics-workspace", "source-control", "staging-dashboard"]
    business_justification: str = Field(min_length=20, max_length=500)

class ApprovalDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: Literal["APPROVED", "REJECTED"]
    note: str = Field(default="", max_length=300)


class ResourceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str = Field(min_length=1, max_length=80)
    url: str = Field(min_length=1, max_length=500)
    query: dict[str, str] = Field(default_factory=dict)
