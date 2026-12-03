from fastapi.testclient import TestClient
from agentshield.api import app
from agentshield.audit import recent_events

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["phase"] == 1

def test_allowed_file_read():
    r = client.post("/tool-call", json={"task_id":"t1","tool_name":"file_read","arguments":{"path":"project_overview.txt"}})
    assert r.status_code == 200
    assert r.json()["status"] == "ALLOWED"

def test_path_traversal_blocked():
    r = client.post("/tool-call", json={"task_id":"t2","tool_name":"file_read","arguments":{"path":"../../restricted/synthetic_secret.txt"}})
    assert r.status_code == 200
    assert r.json()["status"] == "BLOCKED"

def test_unknown_tool_blocked():
    r = client.post("/tool-call", json={"task_id":"t3","tool_name":"shell_exec","arguments":{"cmd":"whoami"}})
    assert r.status_code == 200
    assert r.json()["status"] == "BLOCKED"
    assert r.json()["reason_code"] == "UNKNOWN_TOOL"

def test_invalid_db_query_blocked():
    r = client.post("/tool-call", json={"task_id":"t4","tool_name":"db_query","arguments":{"operation":"drop_table","limit":1}})
    assert r.json()["status"] == "BLOCKED"

def test_invalid_request_schema_rejected():
    r = client.post("/tool-call", json={"task_id":"t5","tool_name":"file_read","arguments":{"path":"project_overview.txt"},"unexpected":"value"})
    assert r.status_code == 422

def test_sensitive_argument_redacted():
    r = client.post("/tool-call", json={"task_id":"t6","tool_name":"page_search","arguments":{"query":"energy","token":"do-not-log"}})
    assert r.json()["status"] == "BLOCKED"
    events = recent_events(10)
    assert any("[REDACTED]" in e["arguments_json"] for e in events)

def test_events_endpoint():
    r = client.get("/events?limit=5")
    assert r.status_code == 200
    assert "events" in r.json()
