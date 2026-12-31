"""Small, conservative helpers for handling text that may contain secrets."""

from __future__ import annotations

import re

_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"(?i)\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
        "[REDACTED_GITHUB_TOKEN]",
    ),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_ACCESS_KEY]"),
    (re.compile(r"(?i)\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_API_KEY]"),
    (
        re.compile(r"(?i)(\b(?:authorization\s*:\s*bearer|bearer)\s+)[A-Za-z0-9._~+/=-]+"),
        r"\1[REDACTED_BEARER_TOKEN]",
    ),
    (
        re.compile(
            r"(?i)(\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*)"
            r"(['\"]?)[^\s'\"&,;]+\2"
        ),
        r"\1[REDACTED]",
    ),
    (
        re.compile(r"(https?://)[^:/\s]+:[^@/\s]+@", re.IGNORECASE),
        r"\1[REDACTED_CREDENTIALS]@",
    ),
)


def redact_secrets(text: str) -> str:
    """Redact common token and credential patterns; this is not a DLP guarantee."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    result = text
    for pattern, replacement in _PATTERNS:
        result = pattern.sub(replacement, result)
    return result
