"""Stateless HTTP interface to the four preserved classifiers."""

import json
import os
import threading
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.concurrency import run_in_threadpool

from phishguard.demo.service import DEFAULT_MODEL, MODELS, DemoService, render_result

WEB = Path(__file__).with_name("web")
MAX_BODY_BYTES = 262_144
HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; "
    "connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; "
    "frame-ancestors 'none'",
}


def reply(payload, status=200, extra=None):
    return JSONResponse(payload, status_code=status, headers={**HEADERS, **(extra or {})})


def create_app(root=Path("."), service=None):
    service = service or DemoService(root)
    gate = threading.Lock()
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/", include_in_schema=False)
    async def home():
        return FileResponse(WEB / "index.html", headers=HEADERS)

    @app.get("/assets/{name}", include_in_schema=False)
    async def assets(name: str):
        if name not in {"app.css", "app.js"}:
            return reply({"status": "not_found"}, 404)
        return FileResponse(WEB / name, headers=HEADERS)

    @app.get("/api/health")
    async def health():
        # Process health is deliberately separate from a real model inference check.
        return reply({"status": "ok", "service": "PhishGuard", "model_readiness": "not_probed"})

    @app.get("/api/models")
    async def models():
        return reply(
            {
                "models": [{"id": k, "name": v} for k, v in MODELS.items()],
                "default": DEFAULT_MODEL,
                "max_characters": 20_000,
            }
        )

    @app.post("/api/analyze")
    async def analyze(request: Request):
        from urllib.parse import urlsplit

        origin = request.headers.get("origin")
        try:
            origin_host = urlsplit(origin).netloc.lower() if origin else None
        except ValueError:
            origin_host = "invalid"
        if request.headers.get("sec-fetch-site") == "cross-site" or (
            origin and origin_host != request.headers.get("host", "").lower()
        ):
            return reply({"status": "invalid", "message": "Use this site's analysis form."}, 403)
        if request.headers.get("content-type", "").split(";")[0].strip() != "application/json":
            return reply({"status": "invalid", "message": "Send a JSON request."}, 415)
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                return reply({"status": "invalid", "message": "Request is too large."}, 413)
            body.extend(chunk)
        try:
            payload = json.loads(body)
            if (
                not isinstance(payload, dict)
                or set(payload) - {"subject", "body", "model"}
                or not isinstance(payload.get("subject", ""), str)
                or not isinstance(payload.get("body"), str)
                or not isinstance(payload.get("model"), str)
            ):
                raise ValueError("invalid_request")
        except (ValueError, RecursionError, UnicodeError):
            return reply({"status": "invalid", "message": "Provide subject, body and model."}, 422)
        if not gate.acquire(blocking=False):
            return reply(
                {"status": "busy", "message": "This instance is busy. Try again shortly."},
                429,
                {"Retry-After": "2"},
            )
        try:
            result = await run_in_threadpool(
                service.analyze, payload.get("subject", ""), payload["body"], payload["model"]
            )
            if result["status"] == "unavailable":
                result = {
                    "status": "unavailable",
                    "message": "The selected model is temporarily unavailable. "
                    "No score was produced.",
                }
            code = {"ok": 200, "invalid": 422, "unavailable": 503}[result["status"]]
            return reply({**result, "html": render_result(result)}, code)
        except Exception:
            # Neither submitted content nor exception text belongs in logs or error bodies.
            return reply({"status": "unavailable", "message": "Analysis is unavailable."}, 503)
        finally:
            gate.release()

    return app
