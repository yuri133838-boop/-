from __future__ import annotations

from fastapi import FastAPI, HTTPException
import requests

from app.extractor import load_and_extract
from app.schemas import (
    ExtractRequest,
    ExtractResponse,
    MatchOut,
    RequirementOut,
)


DEFAULT_REQUIREMENTS: dict[str, list[str]] = {
    "fees": ["fee", "commission", "payment", "手数料", "報酬", "支払"],
    "prohibited_actions": ["prohibited", "forbidden", "禁止", "違反"],
    "termination": ["termination", "cancel", "解除", "解約"],
    "ip_and_rights": ["copyright", "intellectual property", "著作権", "知的財産"],
    "dispute_and_jurisdiction": ["dispute", "jurisdiction", "裁判", "準拠法"],
}

app = FastAPI(
    title="Terms Requirement Extractor",
    description="Fetches terms pages and extracts snippets by required topics.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/extract", response_model=ExtractResponse)
def extract_terms(payload: ExtractRequest) -> ExtractResponse:
    requirements = (
        {item.name: item.keywords for item in payload.requirements}
        if payload.requirements
        else DEFAULT_REQUIREMENTS
    )

    try:
        raw = load_and_extract(
            str(payload.url),
            requirements,
            top_k=payload.top_k,
            verify_ssl=not payload.allow_insecure_ssl,
        )
    except requests.exceptions.SSLError as exc:
        raise HTTPException(
            status_code=400,
            detail=(
                "SSL verification failed. If your environment uses a custom proxy/certificate, "
                "set allow_insecure_ssl=true for testing."
            ),
        ) from exc
    except requests.RequestException as exc:
        raise HTTPException(status_code=400, detail=f"Could not fetch URL: {exc}") from exc

    response_results: list[RequirementOut] = []
    for name, matches in raw["results"].items():
        response_results.append(
            RequirementOut(
                name=name,
                matches=[MatchOut(snippet=m.snippet, score=m.score) for m in matches],
            )
        )

    return ExtractResponse(
        source_url=raw["source_url"],
        fetched_at=raw["fetched_at"],
        text_length=raw["text_length"],
        results=response_results,
    )
