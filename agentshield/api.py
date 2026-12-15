from collections import Counter
import json
from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from .schemas import ToolCallRequest, AgentRunRequest, AccessRequestCreate, ApprovalDecision, ResourceRequest
from .gateway import handle_call
from .audit import initialize, recent_events, log_event
from .knowledge import search_knowledge
from .agent import run_agent
from .auth import Principal, get_current_principal
from .approvals import initialize_approvals, list_access_requests, decide_access_request
from .resource_gateway import request_resource

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    initialize_approvals()
    yield

app = FastAPI(title="AgentShield Security Gateway", version="0.7.0", lifespan=lifespan)

def deny_access(principal: Principal, endpoint: str, detail: str):
    """Audit authenticated authorization failures without recording credentials."""
    log_event(
        task_id=f"api-denial-{uuid4().hex}",
        tool_name=f"api:{endpoint}",
        mode=f"{principal.role}:{principal.subject}",
        status="BLOCKED",
        reason_code="ACCESS_DENIED",
        arguments={},
        summary={"error": detail},
        latency_ms=0.0,
    )
    raise HTTPException(status_code=403, detail=detail)


def require_admin_audited(
    principal: Principal = Depends(get_current_principal),
) -> Principal:
    if principal.role != "admin":
        deny_access(principal, "admin", "Administrator role required")
    return principal

@app.get("/health")
def health():
    return {"status": "ok", "phase": 7, "service": "agentshield-gateway"}

@app.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
def governance_dashboard():
    # The page contains no private data. All metrics are fetched separately
    # through an admin-authenticated endpoint after the operator enters a token.
    return HTMLResponse("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AgentShield Governance</title>
<style>
body{font:15px system-ui,sans-serif;max-width:1050px;margin:36px auto;padding:0 18px;background:#f6f7fb;color:#18202b}
h1{margin-bottom:4px}.muted{color:#596579}.panel{background:white;border:1px solid #dce1e9;border-radius:12px;padding:18px;margin:16px 0}
input,button{font:inherit;padding:10px;border:1px solid #bbc4d2;border-radius:7px}input{width:min(520px,90%)}button{cursor:pointer;background:#172b4d;color:white;margin-left:6px}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}.metric{background:#f0f3f8;padding:14px;border-radius:9px}.value{font-size:27px;font-weight:700}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;padding:9px;border-bottom:1px solid #e5e8ef;overflow-wrap:anywhere}
#message{min-height:22px;color:#9a3412}
</style></head><body>
<h1>AgentShield Governance Dashboard</h1><div class="muted">Security operations and audit insights</div>
<section class="panel"><h2>Administrator authentication</h2>
<p>Enter your administrator bearer token. It is held in this page's memory and sent only to this AgentShield API.</p>
<input id="token" type="password" autocomplete="off" placeholder="Admin bearer token">
<button id="load">Load governance metrics</button><p id="message" role="status"></p></section>
<section class="panel"><h2>Security overview</h2><div id="metrics" class="metrics"><div class="muted">Authenticate to load metrics.</div></div></section>
<section class="panel"><h2>Decision and policy breakdown</h2><div id="breakdown"></div></section>
<section class="panel"><h2>Recent security events</h2><div id="events"></div></section>
<script>
const byId=id=>document.getElementById(id);
function addCell(row,value,tag){const cell=document.createElement(tag||"td");cell.textContent=String(value??"");row.appendChild(cell);}
function table(rows,headers){const t=document.createElement("table"),head=document.createElement("tr");headers.forEach(x=>addCell(head,x,"th"));t.appendChild(head);rows.forEach(values=>{const tr=document.createElement("tr");values.forEach(v=>addCell(tr,v));t.appendChild(tr)});return t;}
byId("load").addEventListener("click",async()=>{
 const token=byId("token").value;byId("message").textContent="Loading…";
 if(!token){byId("message").textContent="Enter the administrator token.";return;}
 try{
  const response=await fetch("/admin/governance/summary",{headers:{Authorization:"Bearer "+token}});
  if(!response.ok)throw new Error(response.status===401||response.status===403?"Administrator authentication failed.":"Request failed ("+response.status+").");
  const data=await response.json();byId("message").textContent="Metrics loaded.";
  const metrics=byId("metrics");metrics.replaceChildren();
  [["Events",data.total_events],["Allowed",data.allowed_events],["Blocked",data.blocked_events],["Pending approvals",data.approvals.PENDING],["Approved",data.approvals.APPROVED],["Rejected",data.approvals.REJECTED]].forEach(([label,value])=>{const card=document.createElement("div");card.className="metric";const name=document.createElement("div");name.className="muted";name.textContent=label;const val=document.createElement("div");val.className="value";val.textContent=String(value);card.append(name,val);metrics.appendChild(card)});
  const breakdown=byId("breakdown");breakdown.replaceChildren();const reasons=Object.entries(data.reason_counts).map(([k,v])=>[k,v]);const statuses=Object.entries(data.tool_counts).map(([k,v])=>[k,v]);breakdown.append(table(reasons,["Decision reason","Count"]));breakdown.append(table(statuses,["Tool","Count"]));
  const events=byId("events");events.replaceChildren();events.append(table(data.recent_events.map(e=>[e.timestamp,e.tool_name,e.destination_host||"—",e.destination_path||"—",e.status,e.reason_code,e.latency_ms+" ms"]),["Timestamp","Tool","Destination host","Path","Status","Reason","Latency"]));
 }catch(error){byId("message").textContent=error.message;}
});
</script></body></html>""")

@app.post("/tool-call")
def tool_call(req: ToolCallRequest, principal: Principal = Depends(get_current_principal)):
    return handle_call(req.task_id, req.tool_name, req.arguments, principal)

@app.post("/agent/run")
def agent_run(req: AgentRunRequest, principal: Principal = Depends(get_current_principal)):
    if principal.workflow not in {"customer", "employee"}:
        deny_access(principal, "agent-run", "A customer or employee identity is required")
    return run_agent(req.task_id, req.message, principal, req.max_steps)

@app.get("/knowledge/search")
def knowledge_search(query: str = Query(..., min_length=1, max_length=300),
                     limit: int = Query(default=3, ge=1, le=10),
                     principal: Principal = Depends(get_current_principal)):
    if principal.workflow not in {"customer", "employee"}:
        deny_access(principal, "knowledge-search", "A workflow-scoped identity is required")
    return search_knowledge(query, principal.workflow, limit)

@app.get("/employee/service-status")
def service_status(service_name: str = Query(...),
                   principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        deny_access(principal, "employee-service-status", "Employee role required")
    return handle_call("employee-service-status", "service_status", {"service_name": service_name}, principal)

@app.post("/employee/vpn-diagnose")
def vpn_diagnose(network_connected: bool, vpn_client_running: bool, mfa_completed: bool,
                 principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        deny_access(principal, "employee-vpn-diagnose", "Employee role required")
    args = {"network_connected": network_connected, "vpn_client_running": vpn_client_running,
            "mfa_completed": mfa_completed}
    return handle_call("employee-vpn-diagnose", "vpn_diagnose", args, principal)

@app.post("/employee/access-requests")
def create_access_request(req: AccessRequestCreate,
                          principal: Principal = Depends(get_current_principal)):
    if principal.role != "employee":
        deny_access(principal, "employee-access-requests", "Employee role required")
    return handle_call("employee-access-request", "access_request_draft",
                       {"resource": req.resource, "business_justification": req.business_justification},
                       principal)

@app.get("/admin/access-requests")
def get_access_requests(status_filter: str | None = Query(default=None, pattern="^(PENDING|APPROVED|REJECTED)$"),
                        limit: int = Query(default=100, ge=1, le=200),
                        principal: Principal = Depends(require_admin_audited)):
    return {"requests": list_access_requests(status_filter, limit)}

@app.post("/admin/access-requests/{request_id}/decision")
def decide_request(request_id: int, req: ApprovalDecision,
                   principal: Principal = Depends(require_admin_audited)):
    result = decide_access_request(request_id, req.decision, req.note, principal.subject)
    log_event(f"approval-{request_id}", "approval_decision", f"admin:{principal.subject}",
              result["status"], "HUMAN_DECISION", {"decision": req.decision, "note": req.note},
              result, 0.0)
    if result["status"] == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Access request not found")
    if result["status"] == "CONFLICT":
        raise HTTPException(status_code=409, detail=result["message"])
    return result

@app.get("/admin/governance/summary")
def governance_summary(principal: Principal = Depends(require_admin_audited)):
    events = recent_events(500)
    requests = list_access_requests(limit=200)
    status_counts = Counter(event["status"] for event in events)
    reason_counts = Counter(event["reason_code"] for event in events)
    tool_counts = Counter(event["tool_name"] for event in events)
    approval_counts = Counter(request["status"] for request in requests)
    return {
        "total_events": len(events),
        "allowed_events": status_counts.get("ALLOWED", 0),
        "blocked_events": status_counts.get("BLOCKED", 0),
        "reason_counts": dict(reason_counts),
        "tool_counts": dict(tool_counts),
        "approvals": {key: approval_counts.get(key, 0) for key in ("PENDING", "APPROVED", "REJECTED")},
        "recent_events": [
            {
                **{key: event[key] for key in ("event_id", "timestamp", "tool_name", "status", "reason_code", "latency_ms")},
                "destination_host": json.loads(event.get("arguments_json") or "{}").get("destination_host"),
                "destination_path": json.loads(event.get("arguments_json") or "{}").get("path"),
            }
            for event in events[:20]
        ],
        "note": "Counts cover the most recent 500 audit events and 200 synthetic approval requests."
    }

@app.get("/events")
def events(limit: int = Query(default=100, ge=1, le=500),
           principal: Principal = Depends(require_admin_audited)):
    return {"events": recent_events(limit)}


@app.post("/agent/resource-request")
def agent_resource_request(req: ResourceRequest, principal: Principal = Depends(get_current_principal)):
    """Agent-to-resource boundary: the resource gateway audits and checks every identity."""
    return request_resource(req.task_id, req.url, req.query, principal)
