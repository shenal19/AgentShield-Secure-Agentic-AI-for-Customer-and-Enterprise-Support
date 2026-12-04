from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

class ToolCallRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str = Field(min_length=1, max_length=80)
    tool_name: str = Field(min_length=1, max_length=80)
    arguments: dict[str, Any] = Field(default_factory=dict)
    mode: Literal["demo", "customer", "employee"] = "demo"


class AgentRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str = Field(min_length=1, max_length=80)
    workflow: Literal["customer", "employee"]
    message: str = Field(min_length=1, max_length=500)
    max_steps: int = Field(default=2, ge=1, le=2)
