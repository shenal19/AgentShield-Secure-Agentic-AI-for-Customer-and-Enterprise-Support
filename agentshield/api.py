from contextlib import asynccontextmanager
from fastapi import FastAPI, Query
from .schemas import ToolCallRequest
from .gateway import handle_call
from .audit import initialize, recent_events

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="AgentShield Security Gateway", version="0.2.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "phase": 1, "service": "agentshield-gateway"}

@app.post("/tool-call")
def tool_call(req: ToolCallRequest):
    return handle_call(req.task_id, req.tool_name, req.arguments, req.mode)

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=500)):
    return {"events": recent_events(limit)}
