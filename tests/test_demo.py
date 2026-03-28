from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == "SUCCESS"
    assert body["data"]["status"] == "ok"


def test_demo_infer_success() -> None:
    response = client.get("/demo-infer", params={"x": 1.5})
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == "SUCCESS"
    assert body["data"]["output"] == 3.0


def test_demo_infer_invalid_input() -> None:
    response = client.get("/demo-infer", params={"x": -1})
    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "INVALID_INPUT"
    assert body["message"] == "x must be non-negative"


def test_demo_infer_missing_param_returns_unified_error() -> None:
    """Missing required query param returns unified { code, message, details } with 422."""
    response = client.get("/demo-infer")
    assert response.status_code == 422
    body = response.json()
    assert "code" in body
    assert body["code"] == "VALIDATION_ERROR"
    assert "message" in body
    assert "details" in body
    assert "errors" in body["details"]


def test_demo_infer_invalid_type_returns_unified_error() -> None:
    """Invalid query type (e.g. x=ss) returns 422 with code, message, details.errors."""
    response = client.get("/demo-infer", params={"x": "ss"})
    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert "message" in body
    assert "Input should be a valid number" in body["message"] or "valid number" in body["message"]
    assert "details" in body
    assert "errors" in body["details"]
    assert len(body["details"]["errors"]) >= 1
    assert body["details"]["errors"][0].get("type") == "float_parsing"


def test_batch_infer_all_success_returns_200_with_results() -> None:
    """Batch with no throwables: 200, data.results filled, data.errors empty."""
    response = client.post(
        "/batch-infer",
        json={"items": [{"id": "a", "x": 1.0}, {"id": "b", "x": 2.0}]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == "SUCCESS"
    assert len(body["data"]["results"]) == 2
    assert body["data"]["errors"] == []
    assert body["data"]["results"][0]["data"]["output"] == 2.0
    assert body["data"]["results"][1]["data"]["output"] == 4.0


def test_batch_infer_collects_throwables_returns_200() -> None:
    """Batch with some invalid items: 200, results + errors both returned."""
    response = client.post(
        "/batch-infer",
        json={
            "items": [
                {"id": "ok1", "x": 1.0},
                {"id": "bad", "x": -1},
                {"id": "ok2", "x": 3.0},
            ]
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == "SUCCESS"
    results = body["data"]["results"]
    errors = body["data"]["errors"]
    assert len(results) == 2
    assert len(errors) == 1
    assert errors[0]["code"] == "INVALID_INPUT"
    assert errors[0]["message"] == "x must be non-negative"
    assert errors[0]["context"]["id"] == "bad"
    assert errors[0]["context"]["x"] == -1

