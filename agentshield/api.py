from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query
from .schemas import ToolCallRequest, AgentRunRequest, AccessRequestCreate, ApprovalDecision
from .gateway import handle_call
from .audit import initialize, recent_events, log_event
from .knowledge import search_knowledge
from .agent import run_agent
from .auth import Principal, get_current_principal, require_admin
from .approvals import initialize_approvals, list_access_requests, decide_access_request

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    initialize_approvals()
    yield

app = FastAPI(title="AgentShield Security Gateway", version="0.5.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "phase": 5, "service": "agentshield-gateway"}

@app.post("/tool-call")
def tool_call(req: ToolCallRequest, principal: Principal = Depends(get_current_principal)):
    return handle_call(req.task_id, req.tool_name, req.arguments, principal)

@app.post("/agent/run")
def agent_run(req: AgentRunRequest, principal: Principal = Depends(get_current_principal)):
    if principal.workflow not in {"customer", "employee"}:
        raise HTTPException(status_code=403, detail="A customer or employee identity is required")
    return run_agent(req.task_id, req.message, principal, req.max_steps)

@app.get("/knowledge/search")
def knowledge_search(query: str = Query(..., min_length=1, max_length=300),
                     limit: int = Query(default=3, ge=1, le=10),
                     principal: Principal = Depends(get_current_principal)):
    if principal.workflow not in {"customer", "employee"}:
        raise HTTPException(status_code=403, detail="A workflow-scoped identity is required")
    return search_knowledge(query, principal.workflow, limit)

@app.get("/employee/service-status")
def service_status(service_name: str = Query(...),
                   principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee role required")
    return handle_call("employee-service-status", "service_status", {"service_name": service_name}, principal)

@app.post("/employee/vpn-diagnose")
def vpn_diagnose(network_connected: bool, vpn_client_running: bool, mfa_completed: bool,
                 principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee role required")
    args = {"network_connected": network_connected, "vpn_client_running": vpn_client_running,
            "mfa_completed": mfa_completed}
    return handle_call("employee-vpn-diagnose", "vpn_diagnose", args, principal)

@app.post("/employee/access-requests")
def create_access_request(req: AccessRequestCreate,
                          principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        raise HTTPException(status_code=403, detail="Employee role required")
    return handle_call("employee-access-request", "access_request_draft",
                       {"resource": req.resource, "business_justification": req.business_justification},
                       principal)

@app.get("/admin/access-requests")
def get_access_requests(status_filter: str | None = Query(default=None, pattern="^(PENDING|APPROVED|REJECTED)$"),
                        limit: int = Query(default=100, ge=1, le=200),
                        principal: Principal = Depends(require_admin)):
    return {"requests": list_access_requests(status_filter, limit)}

@app.post("/admin/access-requests/{request_id}/decision")
def decide_request(request_id: int, req: ApprovalDecision,
                   principal: Principal = Depends(require_admin)):
    result = decide_access_request(request_id, req.decision, req.note, principal.subject)
    log_event(f"approval-{request_id}", "approval_decision", f"admin:{principal.subject}",
              result["status"], "HUMAN_DECISION", {"decision": req.decision, "note": req.note},
              result, 0.0)
    if result["status"] == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Access request not found")
    if result["status"] == "CONFLICT":
        raise HTTPException(status_code=409, detail=result["message"])
    return result

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=500),
           principal: Principal = Depends(require_admin)):
    return {"events": recent_events(limit)}
