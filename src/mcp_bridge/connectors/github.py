"""Read-only access to GitHub's public repository search API."""

from __future__ import annotations

import httpx

API_URL = "https://api.github.com/search/repositories"


def search_repositories(query: str, max_results: int = 5) -> list[dict[str, object]]:
    """Search public GitHub repositories and return a small, selected result set."""
    query = query.strip()
    if not query:
        raise ValueError("query cannot be empty")
    if len(query) > 256:
        raise ValueError("query must be 256 characters or fewer")
    if not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10")

    try:
        response = httpx.get(
            API_URL,
            params={"q": query, "sort": "stars", "order": "desc", "per_page": max_results},
            headers={"Accept": "application/vnd.github+json", "User-Agent": "mcp-bridge/0.1"},
            timeout=10.0,
            follow_redirects=False,
        )
        response.raise_for_status()
        payload = response.json()
    except httpx.TimeoutException as exc:
        raise RuntimeError("GitHub search timed out; try again later") from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(f"GitHub search failed with HTTP {exc.response.status_code}") from exc
    except (httpx.RequestError, ValueError) as exc:
        raise RuntimeError("GitHub search could not be completed") from exc

    if not isinstance(payload, dict):
        raise RuntimeError("GitHub returned an unexpected response")  # noqa: TRY004
    items = payload.get("items", [])
    if not isinstance(items, list):
        raise RuntimeError("GitHub returned an unexpected response")  # noqa: TRY004

    results: list[dict[str, object]] = []
    for item in items[:max_results]:
        if not isinstance(item, dict):
            continue
        results.append(
            {
                "full_name": item.get("full_name"),
                "description": item.get("description"),
                "html_url": item.get("html_url"),
                "stars": item.get("stargazers_count"),
                "language": item.get("language"),
                "license": (item.get("license") or {}).get("spdx_id")
                if isinstance(item.get("license"), dict)
                else None,
            }
        )
    return results
