# Security policy

MCP Bridge is an early, read-only MVP. Do not use it to expose private accounts or personal data to an untrusted MCP host.

## Reporting a vulnerability

Please do not open a public issue containing credentials, access tokens, private account data, or an unpatched exploit. Contact the project maintainer privately through the GitHub repository's security reporting feature when available. Include the affected version, a concise impact description, and safe reproduction steps.

## Current security boundaries

- TikTok credentials are read from `TIKTOK_ACCESS_TOKEN`; the project does not implement OAuth, token refresh, or durable token storage.
- Remote HTTP uses a shared bearer token gate, not a complete OAuth authorization server. Use HTTPS and a trusted deployment boundary; never expose raw HTTP directly to the internet.
- No write, publish, delete, arbitrary shell, or general filesystem tools are included.
- Text redaction is heuristic and must not be treated as a guarantee that sensitive data has been removed.
