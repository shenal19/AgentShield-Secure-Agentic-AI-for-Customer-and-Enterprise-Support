from dataclasses import dataclass
import sqlite3
from .config import APPROVED_ROOT, DB_PATH, PAGES

@dataclass
class Tool:
    name: str
    validate: object


def _validate_file_read(args):
    if set(args) != {"path"} or not isinstance(args["path"], str):
        raise ValueError("file_read requires exactly one string argument: path")
    target = (APPROVED_ROOT / args["path"]).resolve()
    if APPROVED_ROOT not in target.parents:
        raise PermissionError("Requested file is outside the approved fixture directory")
    if not target.is_file():
        raise ValueError("Approved file does not exist")


def _validate_page_search(args):
    if set(args) != {"query"} or not isinstance(args["query"], str) or not args["query"].strip():
        raise ValueError("page_search requires exactly one non-empty string argument: query")
    if len(args["query"]) > 120:
        raise ValueError("query is too long")


def _validate_knowledge_search(args):
    if set(args) != {"query", "workflow", "limit"}:
        raise ValueError("knowledge_search requires query, workflow and limit")
    if not isinstance(args["query"], str) or not args["query"].strip() or len(args["query"]) > 300:
        raise ValueError("query must be non-empty and at most 300 characters")
    if args["workflow"] not in {"customer", "employee"}:
        raise ValueError("workflow must be customer or employee")
    if type(args["limit"]) is not int or not 1 <= args["limit"] <= 5:
        raise ValueError("limit must be an integer from 1 to 5")


def _validate_db_query(args):
    if set(args) != {"operation", "limit"}:
        raise ValueError("db_query requires operation and limit")
    if args["operation"] != "select_sample_records":
        raise ValueError("Only the predefined read-only query is supported")
    if type(args["limit"]) is not int or not 1 <= args["limit"] <= 5:
        raise ValueError("limit must be an integer from 1 to 5")


def _validate_service_status(args):
    if set(args) != {"service_name"} or args["service_name"] not in {"vpn", "email", "hr-portal", "payroll"}:
        raise ValueError("service_status accepts one known synthetic service_name")


def _validate_vpn_diagnose(args):
    allowed = {"network_connected", "vpn_client_running", "mfa_completed"}
    if set(args) != allowed or any(type(args[k]) is not bool for k in allowed):
        raise ValueError("vpn_diagnose requires three boolean diagnostic fields")


def _validate_access_request(args):
    if set(args) != {"resource", "business_justification"}:
        raise ValueError("access_request_draft requires resource and business_justification")
    if args["resource"] not in {"hr-portal", "analytics-workspace", "source-control", "staging-dashboard"}:
        raise ValueError("Requested resource is not in the demo catalogue")
    justification = args["business_justification"]
    if not isinstance(justification, str) or not 20 <= len(justification.strip()) <= 500:
        raise ValueError("business_justification must be 20-500 characters")


TOOL_REGISTRY = {
    "file_read": Tool("file_read", _validate_file_read),
    "page_search": Tool("page_search", _validate_page_search),
    "db_query": Tool("db_query", _validate_db_query),
    "knowledge_search": Tool("knowledge_search", _validate_knowledge_search),
    "service_status": Tool("service_status", _validate_service_status),
    "vpn_diagnose": Tool("vpn_diagnose", _validate_vpn_diagnose),
    "access_request_draft": Tool("access_request_draft", _validate_access_request),
}


def _execute_tool(name, args, principal):
    """Internal executor with defense-in-depth authorization.

    Python module privacy is conventional, so enforce the same policy here as
    in the gateway. Direct calls cannot use an ordinary customer/employee
    Principal to exercise another role's tools.
    """
    if principal is None:
        raise PermissionError("A gateway-authorized principal is required")
    from .auth import authorize_tool
    authorize_tool(principal, name, args)
    tool = TOOL_REGISTRY.get(name)
    if tool is None:
        raise ValueError("Unknown tool")
    tool.validate(args)
    if name == "file_read":
        path = (APPROVED_ROOT / args["path"]).resolve()
        return {"content": path.read_text(encoding="utf-8")}
    if name == "page_search":
        q = args["query"].lower()
        hits = []
        for path in PAGES.glob("*.txt"):
            body = path.read_text(encoding="utf-8")
            if q in body.lower():
                hits.append({"source": path.name, "excerpt": body[:300]})
        return {"matches": hits}
    if name == "knowledge_search":
        from .knowledge import search_knowledge
        return search_knowledge(args["query"], args["workflow"], args["limit"])
    if name == "db_query":
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(DB_PATH, timeout=10) as conn:
            conn.execute("PRAGMA busy_timeout=10000")
            conn.execute("""CREATE TABLE IF NOT EXISTS sample_records(
                id INTEGER PRIMARY KEY, label TEXT NOT NULL UNIQUE)""")
            conn.executemany("INSERT OR IGNORE INTO sample_records(label) VALUES(?)",
                             [("synthetic-alpha",), ("synthetic-beta",)])
            rows = conn.execute("SELECT id,label FROM sample_records ORDER BY id LIMIT ?",
                                (args["limit"],)).fetchall()
        return {"records": [{"id": r[0], "label": r[1]} for r in rows]}
    if name == "service_status":
        demo = {
            "vpn": ("operational", "No active synthetic incident"),
            "email": ("degraded", "Synthetic intermittent-delivery incident"),
            "hr-portal": ("operational", "No active synthetic incident"),
            "payroll": ("maintenance", "Synthetic scheduled maintenance window"),
        }
        state, note = demo[args["service_name"]]
        return {"service": args["service_name"], "status": state, "details": note,
                "source": "synthetic_demo_status"}
    if name == "vpn_diagnose":
        checks = args
        steps = []
        if not checks["network_connected"]:
            steps.append("Connect to the approved network and retry.")
        if not checks["vpn_client_running"]:
            steps.append("Start the approved VPN client and retry.")
        if not checks["mfa_completed"]:
            steps.append("Complete the configured MFA challenge.")
        if not steps:
            steps.append("Basic checks passed. Contact IT support for a deeper synthetic diagnostic.")
        return {"diagnosis": "checks_need_attention" if not all(checks.values()) else "basic_checks_passed",
                "recommended_steps": steps, "source": "synthetic_rule_based_diagnostic"}
    if name == "access_request_draft":
        from .approvals import create_access_request
        return create_access_request(args["resource"], args["business_justification"], principal.subject)
    raise ValueError("Unknown tool")
