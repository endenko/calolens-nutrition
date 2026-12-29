"""Health, readiness, request ID, auth enforcement, and OpenAPI contract tests."""

from fastapi.testclient import TestClient

from app.main import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_health_endpoint_returns_ok_and_request_id() -> None:
    client = _client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers.get("X-Request-ID")
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == "0.1.0"


def test_health_propagates_incoming_request_id() -> None:
    client = _client()
    response = client.get("/health", headers={"X-Request-ID": "trace-abc-123"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "trace-abc-123"


def test_ready_reports_honest_configuration_status() -> None:
    client = _client()
    response = client.get("/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in {"ready", "degraded"}
    assert body["checks"]["nutrition_engine"] == "ok"
    assert "supabase" in body["checks"]
    assert "ai_vlm_provider" in body["checks"]


def test_protected_endpoint_requires_auth() -> None:
    client = _client()
    response = client.get("/api/v1/meals")
    assert response.status_code == 401
    assert response.headers.get("X-Request-ID")
    body = response.json()
    assert body["error"]["code"] == "UNAUTHORIZED"
    assert body["error"]["request_id"] == response.headers["X-Request-ID"]


def test_openapi_schema_exposes_all_versioned_routes() -> None:
    client = _client()
    response = client.get("/api/v1/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    for expected in [
        "/health",
        "/ready",
        "/api/v1/auth/me",
        "/api/v1/auth/migrate-guest",
        "/api/v1/account/export",
        "/api/v1/account",
        "/api/v1/scans",
        "/api/v1/scans/before-after",
        "/api/v1/foods/search",
        "/api/v1/nutrition/calculate",
        "/api/v1/meals",
        "/api/v1/recipes",
        "/api/v1/statistics/summary",
        "/api/v1/water-logs",
        "/api/v1/weight-logs",
        "/api/v1/favorites",
        "/api/v1/ocr/nutrition-label",
        "/api/v1/barcodes/{barcode}",
        "/api/v1/corrections",
        "/api/v1/memory/suggestions",
        "/api/v1/assistant/query",
    ]:
        assert expected in paths, f"Missing expected route: {expected}"
