from fastapi.testclient import TestClient
from agentshield.api import app


admin = TestClient(app, headers={"Authorization": "Bearer test-admin-token"})
customer = TestClient(app, headers={"Authorization": "Bearer test-customer-token"})


def test_governance_summary_requires_admin():
    assert TestClient(app).get("/admin/governance/summary").status_code == 401
    assert customer.get("/admin/governance/summary").status_code == 403


def test_admin_governance_summary_returns_aggregates_only():
    response = admin.get("/admin/governance/summary")
    assert response.status_code == 200
    payload = response.json()
    assert "total_events" in payload
    assert "allowed_events" in payload
    assert "blocked_events" in payload
    assert set(payload["approvals"]) == {"PENDING", "APPROVED", "REJECTED"}
    assert "recent_events" in payload
    for event in payload["recent_events"]:
        required_fields = {"event_id", "timestamp", "tool_name", "status", "reason_code", "latency_ms"}
        optional_fields = {"destination_host", "destination_path"}
        assert required_fields.issubset(event)
        assert set(event).issubset(required_fields | optional_fields)
        assert "arguments_json" not in event
        if event.get("tool_name") == "resource_gateway":
            assert event.get("destination_host")
            assert event.get("destination_path")


def test_dashboard_page_does_not_expose_metrics_without_auth():
    response = TestClient(app).get("/dashboard")
    assert response.status_code == 200
    assert "Admin bearer token" in response.text
    assert "/admin/governance/summary" in response.text


def test_gateway_redacts_sensitive_tool_output(monkeypatch):
    from agentshield.auth import Principal
    import agentshield.gateway as gateway

    monkeypatch.setattr(gateway, "_execute_tool", lambda *args: {
        "message": "Contact analyst@example.com with Bearer abcdefghijklmnop"
    })
    principal = Principal("admin-test", "admin", None, frozenset({"*"}))
    result = gateway.handle_call("dlp-test", "page_search", {"query": "demo"}, principal)
    assert result["status"] == "ALLOWED"
    assert "analyst@example.com" not in result["result"]["message"]
    assert "abcdefghijklmnop" not in result["result"]["message"]
    assert result["output_inspection"]["redacted"] is True



def test_customer_employee_endpoint_denial_is_audited():
    from agentshield.audit import recent_events

    response = customer.get(
        "/employee/service-status",
        params={"service_name": "vpn"},
    )

    assert response.status_code == 403
    event = recent_events(1)[0]
    assert event["tool_name"] == "api:employee-service-status"
    assert event["status"] == "BLOCKED"
    assert event["reason_code"] == "ACCESS_DENIED"
    assert "test-customer-token" not in event["arguments_json"]


def test_customer_admin_endpoint_denial_is_audited():
    from agentshield.audit import recent_events

    response = customer.get("/admin/governance/summary")

    assert response.status_code == 403
    event = recent_events(1)[0]
    assert event["tool_name"] == "api:admin"
    assert event["status"] == "BLOCKED"
    assert event["reason_code"] == "ACCESS_DENIED"
    assert "test-customer-token" not in event["arguments_json"]
