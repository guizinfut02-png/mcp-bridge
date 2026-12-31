"""Read-only TikTok Display API calls using a user-authorized access token."""

from __future__ import annotations

import os
from typing import Any

import httpx

API_ROOT = "https://open.tiktokapis.com/v2"


def _access_token() -> str:
    token = os.environ.get("TIKTOK_ACCESS_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "TikTok is not connected. Set TIKTOK_ACCESS_TOKEN to a user-authorized token "
            "with the required approved scopes; never put it in source code."
        )
    return token


def _request_json(
    method: str,
    path: str,
    *,
    params: dict[str, str],
    body: dict[str, Any] | None = None,
) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {_access_token()}", "Accept": "application/json"}
    try:
        response = httpx.request(
            method,
            f"{API_ROOT}{path}",
            params=params,
            json=body,
            headers=headers,
            timeout=15.0,
            follow_redirects=False,
        )
        response.raise_for_status()
        payload = response.json()
    except httpx.TimeoutException as exc:
        raise RuntimeError("TikTok API request timed out; try again later") from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"TikTok API request failed with HTTP {exc.response.status_code}"
        ) from exc
    except (httpx.RequestError, ValueError) as exc:
        raise RuntimeError("TikTok API request could not be completed") from exc

    if not isinstance(payload, dict):
        raise RuntimeError("TikTok returned an unexpected response")  # noqa: TRY004
    error = payload.get("error")
    if isinstance(error, dict) and error.get("code") not in (None, "ok"):
        code = str(error.get("code", "unknown"))[:80]
        message = str(error.get("message", "request failed"))[:200]
        raise RuntimeError(f"TikTok API error {code}: {message}")
    return payload


def get_profile() -> dict[str, Any]:
    """Return the authorized user's basic profile fields."""
    payload = _request_json(
        "GET",
        "/user/info/",
        params={"fields": "open_id,display_name,avatar_url"},
    )
    data = payload.get("data", {})
    user = data.get("user", {}) if isinstance(data, dict) else {}
    if not isinstance(user, dict):
        raise RuntimeError("TikTok returned an unexpected profile response")  # noqa: TRY004
    return {
        "open_id": user.get("open_id"),
        "display_name": user.get("display_name"),
        "avatar_url": user.get("avatar_url"),
    }


def list_videos(max_count: int = 10) -> list[dict[str, Any]]:
    """List recent videos for the authorized user; never downloads video content."""
    if not 1 <= max_count <= 20:
        raise ValueError("max_count must be between 1 and 20")
    fields = "id,title,video_description,duration,cover_image_url,share_url,create_time"
    payload = _request_json(
        "POST",
        "/video/list/",
        params={"fields": fields},
        body={"max_count": max_count},
    )
    data = payload.get("data", {})
    videos = data.get("videos", []) if isinstance(data, dict) else []
    if not isinstance(videos, list):
        raise RuntimeError("TikTok returned an unexpected video list response")  # noqa: TRY004

    selected: list[dict[str, Any]] = []
    for video in videos[:max_count]:
        if not isinstance(video, dict):
            continue
        selected.append(
            {
                "id": video.get("id"),
                "title": video.get("title"),
                "description": video.get("video_description"),
                "duration_seconds": video.get("duration"),
                "cover_image_url": video.get("cover_image_url"),
                "share_url": video.get("share_url"),
                "created_at": video.get("create_time"),
            }
        )
    return selected
