"""
Integration tests for Jarvis Backend — Phase 1.
Run with: pytest tests/ -v
"""

import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sign_payload(payload: dict) -> str:
    """Compute HMAC-SHA256 signature for a given payload dict."""
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return hmac.new(
        settings.WEBHOOK_SECRET.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()


# ---------------------------------------------------------------------------
# Health Endpoint Tests
# ---------------------------------------------------------------------------

def test_health_check_returns_ok():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app_name"] == settings.APP_NAME
    assert data["version"] == settings.APP_VERSION


def test_readiness_check_returns_status():
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ("ready", "degraded")
    assert "webhook_secret" in data["checks"]
    assert "database_url" in data["checks"]


# ---------------------------------------------------------------------------
# Webhook Endpoint Tests
# ---------------------------------------------------------------------------

def test_webhook_n8n_accepts_valid_payload():
    payload = {
        "event": "task.created",
        "source": "n8n",
        "data": {"task_id": "abc-123", "title": "Test task"},
    }
    signature = _sign_payload(payload)

    response = client.post(
        "/api/v1/webhooks/n8n",
        json=payload,
        headers={"X-Jarvis-Signature": signature},
    )
    assert response.status_code == 202
    data = response.json()
    assert data["status"] == "accepted"
    assert data["event"] == "task.created"


def test_webhook_n8n_rejects_invalid_signature():
    payload = {
        "event": "task.created",
        "source": "n8n",
        "data": {},
    }
    response = client.post(
        "/api/v1/webhooks/n8n",
        json=payload,
        headers={"X-Jarvis-Signature": "invalid_signature_hex"},
    )
    assert response.status_code == 401


def test_webhook_n8n_rejects_missing_signature():
    payload = {"event": "message.received", "source": "telegram", "data": {}}
    response = client.post("/api/v1/webhooks/n8n", json=payload)
    assert response.status_code == 422  # Missing required header


def test_webhook_n8n_handles_unknown_event():
    payload = {
        "event": "unknown.event.type",
        "source": "n8n",
        "data": {},
    }
    signature = _sign_payload(payload)
    response = client.post(
        "/api/v1/webhooks/n8n",
        json=payload,
        headers={"X-Jarvis-Signature": signature},
    )
    # Unknown events are accepted and logged — not rejected
    assert response.status_code == 202
