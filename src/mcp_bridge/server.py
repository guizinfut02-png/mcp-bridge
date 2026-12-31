"""Portable MCP server with local stdio and protected Streamable HTTP modes."""

from __future__ import annotations

import argparse
import hmac
import ipaddress
import json
import os
from collections.abc import Callable
from typing import Any

import uvicorn
from mcp.server import MCPServer

from mcp_bridge.connectors.github import search_repositories
from mcp_bridge.connectors.tiktok import get_profile, list_videos
from mcp_bridge.safety import redact_secrets

mcp = MCPServer(
    "MCP Bridge",
    version="0.1.0",
    instructions=(
        "Portable tools for MCP-compatible AI clients. Service connectors are opt-in and "
        "read-only in this release. Treat connected data as private."
    ),
)


@mcp.tool()
def bridge_status() -> dict[str, str | bool]:
    """Show available connectors and the server's safe, non-secret configuration status."""
    return {
        "server": "MCP Bridge",
        "version": "0.1.0",
        "github_public_search": True,
        "tiktok_connected": bool(os.environ.get("TIKTOK_ACCESS_TOKEN", "").strip()),
        "tiktok_access_mode": "read-only",
        "publishing_enabled": False,
    }


@mcp.tool()
def github_search_repositories(query: str, max_results: int = 5) -> list[dict[str, object]]:
    """Search public GitHub repositories by terms, language, or topic."""
    return search_repositories(query, max_results)


@mcp.tool()
def tiktok_get_profile() -> dict[str, Any]:
    """Read basic profile fields for the TikTok account that authorized this server."""
    return get_profile()


@mcp.tool()
def tiktok_list_videos(max_count: int = 10) -> list[dict[str, Any]]:
    """List recent TikTok video metadata for the authorized account; does not publish."""
    return list_videos(max_count)


@mcp.tool()
def redact_sensitive_text(text: str) -> dict[str, str]:
    """Redact common API keys, bearer tokens, passwords, and URL credentials from text."""
    return {
        "redacted_text": redact_secrets(text),
        "warning": "Heuristic redaction only; review the result before sharing.",
    }


class BearerTokenMiddleware:
    """Minimal constant-time bearer-token gate for the optional HTTP transport."""

    def __init__(self, app: Callable[..., Any], token: str) -> None:
        self.app = app
        self.token = token.encode("utf-8")

    async def __call__(
        self, scope: dict[str, Any], receive: Callable[..., Any], send: Callable[..., Any]
    ) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        supplied = b""
        for key, value in scope.get("headers", []):
            if key.lower() == b"authorization":
                supplied = value
                break
        expected = b"Bearer " + self.token
        if not hmac.compare_digest(supplied, expected):
            body = json.dumps({"error": "unauthorized"}).encode("utf-8")
            await send(
                {
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [
                        (b"content-type", b"application/json"),
                        (b"www-authenticate", b"Bearer"),
                        (b"content-length", str(len(body)).encode("ascii")),
                    ],
                }
            )
            await send({"type": "http.response.body", "body": body})
            return

        await self.app(scope, receive, send)


def _is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run MCP Bridge for compatible AI clients")
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default=os.environ.get("MCP_TRANSPORT", "stdio"),
        help="stdio for local desktop clients; streamable-http for a reachable HTTP endpoint",
    )
    parser.add_argument("--host", default=os.environ.get("MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MCP_PORT", "8000")))
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    if args.transport == "stdio":
        mcp.run(transport="stdio")
        return

    token = os.environ.get("MCP_BEARER_TOKEN", "").strip()
    if not _is_loopback(args.host) and not token:
        raise SystemExit(
            "Refusing to listen beyond localhost without MCP_BEARER_TOKEN. "
            "Do not expose this HTTP server directly to the public internet; use HTTPS."
        )
    if token and len(token) < 24:
        raise SystemExit("MCP_BEARER_TOKEN must be at least 24 characters")

    app = mcp.streamable_http_app(host=args.host)
    if token:
        app.add_middleware(BearerTokenMiddleware, token=token)
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
