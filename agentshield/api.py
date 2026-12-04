from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from .schemas import ToolCallRequest, AgentRunRequest
from .gateway import handle_call
from .audit import initialize, recent_events
from .knowledge import search_knowledge
from .agent import run_agent

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="AgentShield Security Gateway", version="0.2.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "phase": 3, "service": "agentshield-gateway"}

@app.post("/tool-call")
def tool_call(req: ToolCallRequest):
    return handle_call(req.task_id, req.tool_name, req.arguments, req.mode)

@app.post("/agent/run")
def agent_run(req: AgentRunRequest):
    return run_agent(req.task_id, req.workflow, req.message, req.max_steps)

@app.get("/knowledge/search")
def knowledge_search(query: str = Query(..., min_length=1, max_length=300), workflow: str = Query(..., pattern="^(customer|employee)$"), limit: int = Query(default=3, ge=1, le=10)):
    """Search only the selected workflow collection; workflow is not authenticated identity."""
    return search_knowledge(query, workflow, limit)

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=500)):
    return {"events": recent_events(limit)}
