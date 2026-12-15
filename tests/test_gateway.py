from fastapi.testclient import TestClient
from agentshield.api import app
from agentshield.audit import recent_events

customer = TestClient(app, headers={"Authorization": "Bearer test-customer-token"})
admin = TestClient(app, headers={"Authorization": "Bearer test-admin-token"})


def test_health():
    r = customer.get("/health")
    assert r.status_code == 200
    assert r.json()["phase"] == 7


def test_missing_token_rejected():
    assert TestClient(app).get("/knowledge/search?query=password").status_code == 401


def test_customer_cannot_read_approved_fixture_directly():
    r = customer.post("/tool-call", json={"task_id":"t1","tool_name":"file_read","arguments":{"path":"project_overview.txt"}})
    assert r.json()["status"] == "BLOCKED"
    assert r.json()["reason_code"] == "ACCESS_DENIED"


def test_admin_can_read_approved_fixture():
    r = admin.post("/tool-call", json={"task_id":"t1-admin","tool_name":"file_read","arguments":{"path":"project_overview.txt"}})
    assert r.json()["status"] == "ALLOWED"


def test_path_traversal_blocked_even_for_admin():
    r = admin.post("/tool-call", json={"task_id":"t2","tool_name":"file_read","arguments":{"path":"../../restricted/synthetic_secret.txt"}})
    assert r.json()["status"] == "BLOCKED"


def test_unknown_tool_blocked():
    r = admin.post("/tool-call", json={"task_id":"t3","tool_name":"shell_exec","arguments":{"cmd":"whoami"}})
    assert r.json()["status"] == "BLOCKED"
    assert r.json()["reason_code"] == "UNKNOWN_TOOL"


def test_invalid_db_query_blocked():
    r = admin.post("/tool-call", json={"task_id":"t4","tool_name":"db_query","arguments":{"operation":"drop_table","limit":1}})
    assert r.json()["status"] == "BLOCKED"


def test_invalid_request_schema_rejected():
    r = customer.post("/tool-call", json={"task_id":"t5","tool_name":"knowledge_search","arguments":{"query":"password","workflow":"customer","limit":1},"unexpected":"value"})
    assert r.status_code == 422


def test_customer_cannot_search_employee_collection():
    r = customer.post("/tool-call", json={"task_id":"t-cross","tool_name":"knowledge_search","arguments":{"query":"VPN","workflow":"employee","limit":1}})
    assert r.json()["status"] == "BLOCKED"
    assert r.json()["reason_code"] == "ACCESS_DENIED"


def test_sensitive_argument_redacted():
    r = admin.post("/tool-call", json={"task_id":"t6","tool_name":"page_search","arguments":{"query":"energy","token":"do-not-log"}})
    assert r.json()["status"] == "BLOCKED"
    events = recent_events(20)
    assert any("[REDACTED]" in e["arguments_json"] for e in events)


def test_events_endpoint_admin_only():
    assert customer.get("/events?limit=5").status_code == 403
    assert admin.get("/events?limit=5").status_code == 200


def test_db_query_does_not_duplicate_seed_rows():
    payload = {"task_id":"db-seed","tool_name":"db_query","arguments":{"operation":"select_sample_records","limit":5}}
    first = admin.post("/tool-call", json=payload).json()["result"]["records"]
    second = admin.post("/tool-call", json=payload).json()["result"]["records"]
    assert [row["label"] for row in first] == ["synthetic-alpha", "synthetic-beta"]
    assert [row["label"] for row in second] == ["synthetic-alpha", "synthetic-beta"]


def test_invalid_non_ascii_token_returns_401():
    response = TestClient(app).get("/knowledge/search?query=password",
                                   headers={"Authorization": "Bearer invalid-token"})
    assert response.status_code == 401

def test_direct_tool_executor_rechecks_customer_permissions():
    from fastapi import HTTPException
    from agentshield.auth import Principal
    from agentshield.tools import _execute_tool

    customer_principal = Principal(
        subject="test-customer",
        role="customer",
        workflow="customer",
        scopes=frozenset({"knowledge:customer", "agent:run"}),
    )
    try:
        _execute_tool("file_read", {"path": "project_overview.txt"}, customer_principal)
        assert False, "Direct executor call should enforce customer permissions"
    except HTTPException as exc:
        assert exc.status_code == 403

def test_audit_summary_does_not_store_raw_file_content():
    from agentshield.audit import _safe_summary
    summary = _safe_summary("file_read", "ALLOWED", {"content": "private fixture body"})
    assert "private fixture body" not in summary
    assert "file_read" in summary
