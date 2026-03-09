from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Dict, Iterable, List

import certifi
import requests
from bs4 import BeautifulSoup
import urllib3


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


@dataclass(frozen=True)
class MatchResult:
    snippet: str
    score: int


def fetch_url_content(url: str, timeout: int = 20, verify_ssl: bool = True) -> str:
    verify_target: bool | str
    if verify_ssl:
        verify_target = certifi.where()
    else:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        verify_target = False

    response = requests.get(
        url,
        headers=DEFAULT_HEADERS,
        timeout=timeout,
        verify=verify_target,
    )
    response.raise_for_status()
    return response.text


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    return normalize_whitespace(text)


def normalize_whitespace(text: str) -> str:
    lines = []
    for raw_line in text.splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def split_into_segments(text: str, min_length: int = 25) -> List[str]:
    segments = []
    for line in text.splitlines():
        cleaned = line.strip()
        if len(cleaned) >= min_length:
            segments.append(cleaned)
    return segments


def score_segment(segment: str, keywords: Iterable[str]) -> int:
    lowered = segment.lower()
    score = 0
    for keyword in keywords:
        key = keyword.strip().lower()
        if not key:
            continue
        score += len(re.findall(re.escape(key), lowered))
    return score


def extract_required_info(
    text: str,
    requirement_keywords: Dict[str, List[str]],
    top_k: int = 3,
) -> Dict[str, List[MatchResult]]:
    segments = split_into_segments(text)
    result: Dict[str, List[MatchResult]] = {}

    for requirement, keywords in requirement_keywords.items():
        scored = []
        for segment in segments:
            score = score_segment(segment, keywords)
            if score > 0:
                scored.append(MatchResult(snippet=segment, score=score))
        scored.sort(key=lambda x: x.score, reverse=True)
        result[requirement] = scored[:top_k]
    return result


def load_and_extract(
    url: str,
    requirement_keywords: Dict[str, List[str]],
    top_k: int = 3,
    verify_ssl: bool = True,
) -> dict:
    html = fetch_url_content(url, verify_ssl=verify_ssl)
    text = html_to_text(html)
    extracted = extract_required_info(text, requirement_keywords, top_k=top_k)
    return {
        "source_url": url,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "text_length": len(text),
        "results": extracted,
    }
