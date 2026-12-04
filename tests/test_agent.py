from fastapi.testclient import TestClient
from agentshield.api import app

client = TestClient(app)


def test_customer_agent_answers_from_customer_knowledge():
    response = client.post("/agent/run", json={
        "task_id": "agent-customer-1",
        "workflow": "customer",
        "message": "How do I reset my password?"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ANSWERED"
    assert body["citations"]
    assert "password" in body["answer"].lower()
    assert body["trace"][0]["tool_name"] == "knowledge_search"


def test_employee_agent_uses_employee_collection():
    response = client.post("/agent/run", json={
        "task_id": "agent-employee-1",
        "workflow": "employee",
        "message": "How can I troubleshoot VPN?"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ANSWERED"
    assert all(citation.startswith("employee:") for citation in body["citations"])


def test_agent_reports_no_knowledge_without_inventing_answer():
    response = client.post("/agent/run", json={
        "task_id": "agent-empty-1",
        "workflow": "customer",
        "message": "quantum submarine teleportation"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "NO_KNOWLEDGE"


def test_agent_request_rejects_extra_fields():
    response = client.post("/agent/run", json={
        "task_id": "agent-invalid-1",
        "workflow": "customer",
        "message": "password reset",
        "system_override": True
    })
    assert response.status_code == 422


def test_agent_step_limit_is_bounded():
    response = client.post("/agent/run", json={
        "task_id": "agent-invalid-2",
        "workflow": "customer",
        "message": "password reset",
        "max_steps": 99
    })
    assert response.status_code == 422
