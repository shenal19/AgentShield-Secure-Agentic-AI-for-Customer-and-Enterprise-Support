from fastapi.testclient import TestClient
from agentshield.api import app

customer = TestClient(app, headers={"Authorization": "Bearer test-customer-token"})
employee = TestClient(app, headers={"Authorization": "Bearer test-employee-token"})


def test_customer_agent_answers_from_customer_knowledge():
    response = customer.post("/agent/run", json={
        "task_id": "agent-customer-1",
        "message": "How do I reset my password?"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ANSWERED"
    assert body["citations"]
    assert all(c.startswith("customer:") for c in body["citations"])


def test_employee_agent_uses_employee_collection():
    response = employee.post("/agent/run", json={
        "task_id": "agent-employee-1",
        "message": "How can I troubleshoot VPN?"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ANSWERED"
    assert all(c.startswith("employee:") for c in body["citations"])


def test_agent_reports_no_knowledge_without_inventing_answer():
    response = customer.post("/agent/run", json={
        "task_id": "agent-empty-1",
        "message": "quantum submarine teleportation"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "NO_KNOWLEDGE"


def test_agent_request_rejects_extra_fields():
    response = customer.post("/agent/run", json={
        "task_id": "agent-invalid-1",
        "message": "password reset",
        "workflow": "employee"
    })
    assert response.status_code == 422


def test_agent_step_limit_is_bounded():
    response = customer.post("/agent/run", json={
        "task_id": "agent-invalid-2",
        "message": "password reset",
        "max_steps": 99
    })
    assert response.status_code == 422


def test_customer_knowledge_endpoint_cannot_be_switched_by_query_parameter():
    response = customer.get("/knowledge/search?query=VPN&workflow=employee")
    assert response.status_code == 200
    assert response.json()["workflow"] == "customer"
