from __future__ import annotations

from fastapi.testclient import TestClient
import requests

from app.extractor import MatchResult
from app import main


def test_extract_endpoint_with_custom_requirement(monkeypatch) -> None:
    def fake_load_and_extract(
        url: str,
        requirements: dict[str, list[str]],
        top_k: int = 3,
        verify_ssl: bool = True,
    ) -> dict:
        return {
            "source_url": url,
            "fetched_at": "2026-03-09T00:00:00+00:00",
            "text_length": 1200,
            "results": {
                "fees": [
                        MatchResult(
                        snippet="Payment terms are listed in this paragraph.",
                        score=2,
                    )
                ]
            },
        }

    monkeypatch.setattr(main, "load_and_extract", fake_load_and_extract)

    client = TestClient(main.app)
    response = client.post(
        "/extract",
        json={
            "url": "https://example.com/terms",
            "requirements": [{"name": "fees", "keywords": ["payment"]}],
            "top_k": 2,
        },
    )
    assert response.status_code == 200
    assert response.json()["results"][0]["name"] == "fees"
    assert response.json()["results"][0]["matches"][0]["score"] == 2


def test_health_endpoint() -> None:
    client = TestClient(main.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_extract_endpoint_returns_400_when_fetch_fails(monkeypatch) -> None:
    def fake_load_and_extract(
        url: str,
        requirements: dict[str, list[str]],
        top_k: int = 3,
        verify_ssl: bool = True,
    ) -> dict:
        raise requests.RequestException("network error")

    monkeypatch.setattr(main, "load_and_extract", fake_load_and_extract)
    client = TestClient(main.app)
    response = client.post("/extract", json={"url": "https://example.com"})
    assert response.status_code == 400


def test_extract_endpoint_can_disable_ssl_verification(monkeypatch) -> None:
    observed = {"verify_ssl": True}

    def fake_load_and_extract(
        url: str,
        requirements: dict[str, list[str]],
        top_k: int = 3,
        verify_ssl: bool = True,
    ) -> dict:
        observed["verify_ssl"] = verify_ssl
        return {
            "source_url": url,
            "fetched_at": "2026-03-09T00:00:00+00:00",
            "text_length": 10,
            "results": {},
        }

    monkeypatch.setattr(main, "load_and_extract", fake_load_and_extract)
    client = TestClient(main.app)
    response = client.post(
        "/extract",
        json={"url": "https://example.com", "allow_insecure_ssl": True},
    )
    assert response.status_code == 200
    assert observed["verify_ssl"] is False
