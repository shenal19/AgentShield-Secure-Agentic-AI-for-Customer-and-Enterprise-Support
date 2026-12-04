from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Query
from .schemas import ToolCallRequest, AgentRunRequest
from .gateway import handle_call
from .audit import initialize, recent_events
from .knowledge import search_knowledge
from .agent import run_agent
from .auth import Principal, get_current_principal, require_admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="AgentShield Security Gateway", version="0.4.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "phase": 4, "service": "agentshield-gateway"}

@app.post("/tool-call")
def tool_call(req: ToolCallRequest, principal: Principal = Depends(get_current_principal)):
    return handle_call(req.task_id, req.tool_name, req.arguments, principal)

@app.post("/agent/run")
def agent_run(req: AgentRunRequest, principal: Principal = Depends(get_current_principal)):
    if principal.workflow not in {"customer", "employee"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="A customer or employee identity is required")
    return run_agent(req.task_id, req.message, principal, req.max_steps)

@app.get("/knowledge/search")
def knowledge_search(
    query: str = Query(..., min_length=1, max_length=300),
    limit: int = Query(default=3, ge=1, le=10),
    principal: Principal = Depends(get_current_principal),
):
    if principal.workflow not in {"customer", "employee"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="A workflow-scoped identity is required")
    # Workflow is derived from the authenticated identity, never from query parameters.
    return search_knowledge(query, principal.workflow, limit)

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=500),
           principal: Principal = Depends(require_admin)):
    return {"events": recent_events(limit)}
