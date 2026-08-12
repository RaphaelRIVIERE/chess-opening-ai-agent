"""Test basique du endpoint de santé."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthcheck_repond_ok():
    """Le healthcheck doit renvoyer 200 et un statut ok."""
    response = client.get("/api/v1/healthcheck")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
