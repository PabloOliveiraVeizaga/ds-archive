from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.config import Settings
from app.main import create_app
from tests.conftest import ORIGIN


class Item(BaseModel):
    name: str


@pytest.fixture
def guarded(settings: Settings) -> Iterator[TestClient]:
    """App with throwaway routes to exercise the error shape and the mutation guard."""
    app: FastAPI = create_app(settings)

    @app.post("/api/_echo")
    def echo(item: Item) -> Item:
        return item

    @app.delete("/api/_echo")
    def delete_echo() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/api/_boom")
    def boom() -> None:
        raise RuntimeError("secret-api-key-123")

    with TestClient(app, base_url="http://localhost", raise_server_exceptions=False) as c:
        yield c


def test_health_ok(client: TestClient) -> None:
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "version": "0.1.0", "database": "ok"}


def test_openapi_available(client: TestClient) -> None:
    assert client.get("/openapi.json").status_code == 200


def test_foreign_host_rejected(client: TestClient) -> None:
    r = client.get("/api/health", headers={"host": "evil.example"})
    assert r.status_code == 400


def test_loopback_ip_host_allowed(client: TestClient) -> None:
    assert client.get("/api/health", headers={"host": "127.0.0.1:8000"}).status_code == 200


def test_cors_preflight_for_vite_origin(client: TestClient) -> None:
    r = client.options(
        "/api/health",
        headers={"Origin": ORIGIN, "Access-Control-Request-Method": "GET"},
    )
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == ORIGIN


def test_cors_rejects_other_origin(client: TestClient) -> None:
    r = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in r.headers


def test_unknown_route_uses_error_shape(client: TestClient) -> None:
    r = client.get("/api/nope")
    assert r.status_code == 404
    body = r.json()
    assert body["error"]["code"] == "not_found"
    assert set(body["error"]) == {"code", "message", "details"}


def test_validation_error_uses_error_shape(guarded: TestClient) -> None:
    r = guarded.post("/api/_echo", json={"wrong": 1}, headers={"Origin": ORIGIN})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"
    assert r.json()["error"]["details"]["errors"]


def test_unhandled_error_is_generic_and_leaks_nothing(guarded: TestClient) -> None:
    r = guarded.get("/api/_boom")
    assert r.status_code == 500
    err = r.json()["error"]
    assert err["code"] == "internal_error"
    assert "secret-api-key-123" not in r.text
    assert len(err["details"]["request_id"]) == 12


def test_mutation_without_origin_blocked(guarded: TestClient) -> None:
    r = guarded.post("/api/_echo", json={"name": "x"})
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "forbidden_origin"


def test_mutation_from_foreign_origin_blocked(guarded: TestClient) -> None:
    r = guarded.post("/api/_echo", json={"name": "x"}, headers={"Origin": "http://evil.example"})
    assert r.status_code == 403


def test_cross_site_form_post_blocked(guarded: TestClient) -> None:
    r = guarded.post("/api/_echo", data={"name": "x"}, headers={"Origin": ORIGIN})
    assert r.status_code == 415
    assert r.json()["error"]["code"] == "unsupported_media_type"


def test_json_mutation_from_vite_origin_allowed(guarded: TestClient) -> None:
    r = guarded.post("/api/_echo", json={"name": "x"}, headers={"Origin": ORIGIN})
    assert r.status_code == 200
    assert r.json() == {"name": "x"}


def test_bodyless_delete_with_allowed_origin(guarded: TestClient) -> None:
    assert guarded.delete("/api/_echo", headers={"Origin": ORIGIN}).status_code == 200
