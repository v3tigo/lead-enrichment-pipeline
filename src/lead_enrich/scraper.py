"""Lightweight HTML text extractor for public company websites."""

from __future__ import annotations

import re
from html.parser import HTMLParser

import requests


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip:
            cleaned = data.strip()
            if cleaned:
                self._parts.append(cleaned)

    def get_text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self._parts)).strip()


def html_to_text(html: str, max_chars: int = 2500) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    return parser.get_text()[:max_chars]


def fetch_company_context(domain: str, timeout: int = 10) -> tuple[str, str]:
    """Fetch public homepage text for a domain; falls back gracefully on network errors."""
    url = domain if domain.startswith("http") else f"https://{domain.strip()}"
    try:
        resp = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "LeadEnrichmentBot/1.0"},
        )
        resp.raise_for_status()
        text = html_to_text(resp.text)
        return ("fetched", text or "Empty homepage content.")
    except requests.RequestException as err:
        return (f"fallback:{type(err).__name__}", f"Website unreachable ({err}).")
