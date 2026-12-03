
"""Автоматические тесты доступности REST API."""

from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


def test_health():
    """Проверяет доступность приложения и содержимое ответа /health."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Warehouse Audit",
    }
