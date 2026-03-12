from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from typing import List, Optional
from urllib.parse import parse_qs, quote_plus, unquote, urlparse
from urllib.request import Request, urlopen

from app.core.config import settings


SEARCH_RESULT_PATTERN = re.compile(
    r'<a[^>]+class="[^"]*result__a[^"]*"[^>]+href="(?P<href>[^"]+)"[^>]*>(?P<title>.*?)</a>',
    re.IGNORECASE | re.DOTALL,
)
SNIPPET_PATTERN = re.compile(
    r'<a[^>]+class="[^"]*result__snippet[^"]*"[^>]*>(?P<snippet>.*?)</a>|<div[^>]+class="[^"]*result__snippet[^"]*"[^>]*>(?P<divsnippet>.*?)</div>',
    re.IGNORECASE | re.DOTALL,
)
SCRIPT_PATTERN = re.compile(r"<script.*?>.*?</script>", re.IGNORECASE | re.DOTALL)
STYLE_PATTERN = re.compile(r"<style.*?>.*?</style>", re.IGNORECASE | re.DOTALL)
TAG_PATTERN = re.compile(r"<[^>]+>")
WHITESPACE_PATTERN = re.compile(r"\s+")


@dataclass(frozen=True)
class WebCandidate:
    url: str
    title: str
    snippet: str
    content: str


class LiveWebSourceService:
    def __init__(self) -> None:
        self.enabled = settings.plagiarism_live_sources_enabled
        self.provider = settings.plagiarism_search_provider
        self.timeout_seconds = settings.plagiarism_request_timeout_seconds
        self.max_results = settings.plagiarism_search_results_per_query
        self.user_agent = settings.plagiarism_user_agent
        self.excluded_domains = set(settings.plagiarism_excluded_domains)

    def search(self, sentence: str) -> List[WebCandidate]:
        if not self.enabled:
            return []

        query = self._build_query(sentence)
        if not query:
            return []

        if self.provider == "duckduckgo":
            return self._search_duckduckgo(query)

        return []

    def _search_duckduckgo(self, query: str) -> List[WebCandidate]:
        url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        html_text = self._fetch_text(url)
        if not html_text:
            return []

        results: List[WebCandidate] = []
        snippets = [
            self._clean_html(match.group("snippet") or match.group("divsnippet") or "")
            for match in SNIPPET_PATTERN.finditer(html_text)
        ]

        for index, match in enumerate(SEARCH_RESULT_PATTERN.finditer(html_text)):
            href = html.unescape(match.group("href"))
            title = self._clean_html(match.group("title"))
            resolved_url = self._resolve_duckduckgo_url(href)
            if not resolved_url or not resolved_url.startswith(("http://", "https://")):
                continue
            if self._is_excluded_domain(resolved_url):
                continue

            content = self._fetch_page_excerpt(resolved_url)
            if not content:
                continue

            snippet = snippets[index] if index < len(snippets) else ""
            results.append(
                WebCandidate(
                    url=resolved_url,
                    title=title or resolved_url,
                    snippet=snippet,
                    content=content,
                )
            )
            if len(results) >= self.max_results:
                break

        return results

    def _build_query(self, sentence: str) -> str:
        cleaned = WHITESPACE_PATTERN.sub(" ", sentence).strip().strip('"')
        if len(cleaned.split()) < 6:
            return ""
        if len(cleaned) > 220:
            cleaned = cleaned[:220].rsplit(" ", 1)[0]
        return f"\"{cleaned}\""

    def _fetch_page_excerpt(self, url: str) -> str:
        body = self._fetch_text(url)
        if not body:
            return ""

        body = SCRIPT_PATTERN.sub(" ", body)
        body = STYLE_PATTERN.sub(" ", body)
        body = self._clean_html(body)
        if len(body) > 12000:
            body = body[:12000]
        return body

    def _fetch_text(self, url: str) -> str:
        try:
            request = Request(
                url,
                headers={
                    "User-Agent": self.user_agent,
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            with urlopen(request, timeout=self.timeout_seconds) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="ignore")
        except Exception:
            return ""

    def _resolve_duckduckgo_url(self, href: str) -> str:
        if href.startswith("//"):
            return f"https:{href}"
        if href.startswith("http://") or href.startswith("https://"):
            return href
        if href.startswith("/l/?"):
            query = parse_qs(urlparse(href).query)
            target = query.get("uddg", [""])[0]
            return unquote(target)
        return ""

    def _clean_html(self, value: str) -> str:
        cleaned = TAG_PATTERN.sub(" ", value)
        cleaned = html.unescape(cleaned)
        return WHITESPACE_PATTERN.sub(" ", cleaned).strip()

    def _is_excluded_domain(self, url: str) -> bool:
        hostname = (urlparse(url).hostname or "").lower()
        if not hostname:
            return True
        return any(
            hostname == domain or hostname.endswith(f".{domain}")
            for domain in self.excluded_domains
        )


def serialize_web_candidates(candidates: List[WebCandidate]) -> str:
    return json.dumps(
        [
            {
                "url": candidate.url,
                "title": candidate.title,
                "snippet": candidate.snippet,
                "content": candidate.content,
            }
            for candidate in candidates
        ]
    )


def deserialize_web_candidates(payload: str) -> List[WebCandidate]:
    if not payload:
        return []
    try:
        data = json.loads(payload)
    except Exception:
        return []

    parsed: List[WebCandidate] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        parsed.append(
            WebCandidate(
                url=str(item.get("url", "")),
                title=str(item.get("title", "")),
                snippet=str(item.get("snippet", "")),
                content=str(item.get("content", "")),
            )
        )
    return parsed
