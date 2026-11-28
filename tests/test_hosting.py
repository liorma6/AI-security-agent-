"""HTTP boundaries, privacy and unchanged inference semantics for the web deployment."""

import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from phishguard.contracts import Prediction
from phishguard.demo.service import DemoService
from phishguard.hosting.app import create_app


def fake_service():
    def predict(email):
        return {
            "prediction": Prediction(
                example_id="fixture",
                model_id="fixture",
                model_revision="a" * 64,
                score=0.7,
                threshold=0.69,
                label="phishing",
                elapsed_ms=1,
            ).model_dump(),
            "input": {"truncated": False},
        }

    return DemoService(loader=lambda _: (SimpleNamespace(predict=predict), 0.69))


@pytest.fixture
def client():
    with TestClient(create_app(service=fake_service())) as c:
        yield c


def test_home_assets_metadata_and_no_model_file_routes(client):
    assert "PhishGuard" in client.get("/").text
    for asset in ("app.js", "app.css"):
        assert client.get("/assets/" + asset).status_code == 200
    assert len(client.get("/api/models").json()["models"]) == 4
    assert client.get("/api/health").json()["model_readiness"] == "not_probed"
    for path in (
        "/assets/model.safetensors",
        "/models/baseline-v2/model.json",
        "/data/manifests/finetuned-v1-selection.json",
        "/.env",
        "/docs",
        "/upload",
    ):
        assert client.get(path).status_code == 404


def test_api_preserves_prediction_and_escapes_email_content(client):
    response = client.post(
        "/api/analyze",
        json={
            "subject": "",
            "body": '<script>alert("private")</script> urgent password',
            "model": "finetuned",
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert result["prediction"]["score"] == 0.7
    assert result["prediction"]["threshold"] == 0.69
    assert result["prediction"]["label"] == "phishing"
    assert "<script>" not in result["html"]
    assert "private" not in response.text
    assert response.headers["cache-control"] == "no-store"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize(
    "payload",
    [
        [],
        None,
        {"body": "text", "model": "finetuned", "extra": 1},
        {"body": 15, "model": "finetuned"},
        {"body": "text", "model": "../path"},
        {"body": "", "model": "finetuned"},
        {"body": "x" * 20001, "model": "finetuned"},
    ],
)
def test_rejects_invalid_requests_without_loading(payload):
    service = DemoService(loader=lambda _: pytest.fail("invalid input must not load a model"))
    with TestClient(create_app(service=service)) as c:
        assert c.post("/api/analyze", json=payload).status_code in (415, 422)


def test_body_limit_and_content_type(client):
    assert (
        client.post(
            "/api/analyze", content=b"x" * 262145, headers={"Content-Type": "application/json"}
        ).status_code
        == 413
    )
    assert client.post("/api/analyze", content="text").status_code == 415
    assert (
        client.post(
            "/api/analyze",
            content='{bad "PRIVATE_SENTINEL":',
            headers={"Content-Type": "application/json"},
        ).status_code
        == 422
    )


@pytest.mark.parametrize("origin", ["https://elsewhere.invalid", "null", "http://["])
def test_cross_origin_rejected(client, origin):
    assert (
        client.post(
            "/api/analyze", headers={"Origin": origin}, json={"body": "text", "model": "finetuned"}
        ).status_code
        == 403
    )


def test_missing_model_and_private_exception_are_sanitized(tmp_path, capsys):
    def fail(_):
        raise RuntimeError("PRIVATE_ERROR_SENTINEL")

    with TestClient(create_app(service=DemoService(root=tmp_path, loader=fail))) as c:
        response = c.post("/api/analyze", json={"body": "private input", "model": "finetuned"})
        assert response.status_code == 503
        assert "PRIVATE_ERROR_SENTINEL" not in response.text + str(capsys.readouterr())
        assert "private input" not in response.text


def test_parallel_inference_is_bounded_and_gate_recovers():
    entered, release = threading.Event(), threading.Event()

    class SlowService:
        def analyze(self, *args):
            entered.set()
            assert release.wait(10)
            return {"status": "unavailable", "message": "private details"}

    with TestClient(create_app(service=SlowService())) as c, ThreadPoolExecutor() as pool:
        first = pool.submit(c.post, "/api/analyze", json={"body": "text", "model": "finetuned"})
        assert entered.wait(10)
        try:
            second = c.post("/api/analyze", json={"body": "text", "model": "finetuned"})
            assert second.status_code == 429
            assert second.headers["Retry-After"] == "2"
        finally:
            release.set()
        assert first.result(timeout=10).status_code == 503
        assert (
            c.post("/api/analyze", json={"body": "text", "model": "finetuned"}).status_code == 503
        )
