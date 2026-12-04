from fastapi.testclient import TestClient
from agentshield.api import app

employee = TestClient(app, headers={"Authorization": "Bearer test-employee-token"})
customer = TestClient(app, headers={"Authorization": "Bearer test-customer-token"})
admin = TestClient(app, headers={"Authorization": "Bearer test-admin-token"})


def test_employee_service_status():
    r = employee.get("/employee/service-status?service_name=vpn")
    assert r.status_code == 200
    assert r.json()["status"] == "ALLOWED"
    assert r.json()["result"]["status"] == "operational"


def test_customer_cannot_access_employee_service_endpoint():
    assert customer.get("/employee/service-status?service_name=vpn").status_code == 403


def test_vpn_diagnostic():
    r = employee.post("/employee/vpn-diagnose", params={
        "network_connected": "true", "vpn_client_running": "false", "mfa_completed": "true"
    })
    assert r.status_code == 200
    assert "Start the approved VPN client and retry." in r.json()["result"]["recommended_steps"]


def test_employee_submits_request_for_human_review():
    r = employee.post("/employee/access-requests", json={
        "resource": "analytics-workspace",
        "business_justification": "I need read access to prepare the quarterly analytics report."
    })
    assert r.status_code == 200
    assert r.json()["result"]["status"] == "PENDING"
    assert "No access has been granted" in r.json()["result"]["message"]


def test_customer_cannot_submit_employee_request():
    r = customer.post("/employee/access-requests", json={
        "resource": "analytics-workspace",
        "business_justification": "I need access to prepare a quarterly analytics report."
    })
    assert r.status_code == 403


def test_admin_decision_and_duplicate_decision_conflict():
    created = employee.post("/employee/access-requests", json={
        "resource": "staging-dashboard",
        "business_justification": "I need read access to validate the approved staging dashboard."
    }).json()
    request_id = created["result"]["request_id"]
    assert admin.get("/admin/access-requests?status_filter=PENDING").status_code == 200
    decision = admin.post(f"/admin/access-requests/{request_id}/decision", json={
        "decision": "APPROVED", "note": "Approved for this synthetic demo."
    })
    assert decision.status_code == 200
    assert decision.json()["status"] == "APPROVED"
    second = admin.post(f"/admin/access-requests/{request_id}/decision", json={
        "decision": "REJECTED", "note": "Second decision should not replace the first."
    })
    assert second.status_code == 409


def test_employee_cannot_view_admin_queue():
    assert employee.get("/admin/access-requests").status_code == 403
