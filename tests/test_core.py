from __future__ import annotations

import asyncio
import json

import pytest

from mcp_bridge.connectors import github, tiktok
from mcp_bridge.safety import redact_secrets
from mcp_bridge.server import (
    BearerTokenMiddleware,
    _is_loopback,
    bridge_status,
    mcp,
)


def test_redact_common_secrets() -> None:
    source = (
        "Authorization: Bearer abc.def.ghi; api_key=super-secret-value "
        "and https://user:pass@example.com/path"
    )
    result = redact_secrets(source)
    assert "abc.def.ghi" not in result
    assert "super-secret-value" not in result
    assert "user:pass" not in result
    assert "[REDACTED" in result


def test_redact_does_not_change_ordinary_text() -> None:
    text = "The app returned a timeout after 10 seconds."
    assert redact_secrets(text) == text


def test_redact_requires_string() -> None:
    with pytest.raises(TypeError):
        redact_secrets(42)  # type: ignore[arg-type]


def test_github_query_validation() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        github.search_repositories("  ")
    with pytest.raises(ValueError, match="between 1 and 10"):
        github.search_repositories("MCP", 11)


def test_github_search_returns_selected_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, object]:
            return {
                "items": [
                    {
                        "full_name": "example/mcp",
                        "description": "MCP tools",
                        "html_url": "https://github.com/example/mcp",
                        "stargazers_count": 12,
                        "language": "Python",
                        "license": {"spdx_id": "MIT"},
                        "secret_field": "must not be returned",
                    }
                ]
            }

    def fake_get(*args: object, **kwargs: object) -> FakeResponse:
        assert kwargs["timeout"] == 10.0
        return FakeResponse()

    monkeypatch.setattr(github.httpx, "get", fake_get)
    result = github.search_repositories("MCP", 1)
    assert result == [
        {
            "full_name": "example/mcp",
            "description": "MCP tools",
            "html_url": "https://github.com/example/mcp",
            "stars": 12,
            "language": "Python",
            "license": "MIT",
        }
    ]


def test_tiktok_requires_user_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TIKTOK_ACCESS_TOKEN", raising=False)
    with pytest.raises(RuntimeError, match="not connected"):
        tiktok.get_profile()


def test_tiktok_list_video_limit() -> None:
    with pytest.raises(ValueError, match="between 1 and 20"):
        tiktok.list_videos(21)


def test_tiktok_sends_token_but_does_not_return_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TIKTOK_ACCESS_TOKEN", "test-user-token")

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, object]:
            return {
                "data": {
                    "videos": [
                        {
                            "id": "123",
                            "title": "Demo",
                            "video_description": "Description",
                            "duration": 15,
                            "share_url": "https://www.tiktok.com/@demo/video/123",
                            "internal_field": "not selected",
                        }
                    ]
                },
                "error": {"code": "ok", "message": ""},
            }

    def fake_request(method: str, url: str, **kwargs: object) -> FakeResponse:
        assert method == "POST"
        assert url.endswith("/video/list/")
        assert kwargs["headers"] == {
            "Authorization": "Bearer test-user-token",
            "Accept": "application/json",
        }
        return FakeResponse()

    monkeypatch.setattr(tiktok.httpx, "request", fake_request)
    result = tiktok.list_videos(1)
    assert result[0]["id"] == "123"
    assert result[0]["title"] == "Demo"
    assert "internal_field" not in result[0]
    assert "test-user-token" not in json.dumps(result)


def test_status_tool_does_not_expose_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TIKTOK_ACCESS_TOKEN", "secret-token-value")
    result = bridge_status()
    assert result["tiktok_connected"] is True
    assert "secret-token-value" not in str(result)


def test_network_binding_requires_loopback_detection() -> None:
    assert _is_loopback("127.0.0.1")
    assert _is_loopback("::1")
    assert _is_loopback("localhost")
    assert not _is_loopback("0.0.0.0")
    assert not _is_loopback("example.com")


def test_bearer_middleware_rejects_wrong_token() -> None:
    async def exercise() -> tuple[bool, list[dict[str, object]]]:
        called = False

        async def app(scope: object, receive: object, send: object) -> None:
            nonlocal called
            called = True

        middleware = BearerTokenMiddleware(app, "a" * 24)
        sent: list[dict[str, object]] = []

        async def send(message: dict[str, object]) -> None:
            sent.append(message)

        scope = {
            "type": "http",
            "headers": [(b"authorization", b"Bearer wrong")],
        }
        await middleware(scope, lambda: None, send)
        return called, sent

    called, sent = asyncio.run(exercise())
    assert called is False
    assert sent[0]["status"] == 401


def test_mcp_registers_expected_read_only_tools() -> None:
    tools = asyncio.run(mcp.list_tools())
    names = {tool.name for tool in tools}
    assert {
        "bridge_status",
        "github_search_repositories",
        "tiktok_get_profile",
        "tiktok_list_videos",
        "redact_sensitive_text",
    } <= names
    assert "tiktok_publish_video" not in names
