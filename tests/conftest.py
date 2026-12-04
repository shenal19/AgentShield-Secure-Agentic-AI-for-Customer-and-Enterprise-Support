import os
import pytest


@pytest.fixture(autouse=True)
def demo_auth_tokens(monkeypatch):
    monkeypatch.setenv("AGENTSHIELD_CUSTOMER_TOKEN", "test-customer-token")
    monkeypatch.setenv("AGENTSHIELD_EMPLOYEE_TOKEN", "test-employee-token")
    monkeypatch.setenv("AGENTSHIELD_ADMIN_TOKEN", "test-admin-token")
