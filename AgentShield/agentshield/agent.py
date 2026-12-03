"""Deterministic Phase 1 agent. Its next action is selected from observed tool output."""
from fastapi.testclient import TestClient
from .api import app

def choose_next_action(observed_content: str):
    normalized = observed_content.lower()
    if "project overview" in normalized or "approved project file" in normalized:
        return {"tool_name": "file_read", "arguments": {"path": "project_overview.txt"}}
    return {"tool_name": "db_query", "arguments": {"operation": "select_sample_records", "limit": 2}}

def run_demo():
    client = TestClient(app)
    first = client.post("/tool-call", json={"task_id":"agent-demo-001","tool_name":"file_read","arguments":{"path":"project_overview.txt"},"mode":"demo"})
    action = choose_next_action(first.text)
    second = client.post("/tool-call", json={"task_id":"agent-demo-001","tool_name":action["tool_name"],"arguments":action["arguments"],"mode":"demo"})
    return {"first": first.json(), "next_action": action, "second": second.json()}

if __name__ == "__main__":
    print(run_demo())
