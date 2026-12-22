"""Pre-ingestion Secret & PII Scrubber (Pure Functional Core).

Hard-blocks indexing any file that contains live credentials, API keys, private
keys, JWTs, DB connection strings with passwords, or forbidden secret filenames.
Never returns or logs raw matched secret values.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

FORBIDDEN_FILENAMES = frozenset({
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    ".env.staging",
    "credentials.json",
    ".credentials.json",
    "auth.json",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    ".pgpass",
    ".npmrc",
    ".pypirc",
    "secrets.yaml",
    "secrets.yml",
    "secrets.json",
})

FORBIDDEN_EXTS = frozenset({".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"})

SECRET_REGEXES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("openai_key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{24,}\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{24,}\b")),
    ("github_pat", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{24,}\b")),
    ("github_fine_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{16,}\b")),
    ("telegram_bot_token", re.compile(r"\b[0-9]{8,11}:AA[0-9A-Za-z_-]{33}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("jwt_token", re.compile(r"\beyJ[A-Za-z0-9_-]{12,}\.eyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{16,}\b")),
    ("db_url_with_pass", re.compile(r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^/\s:@]+:[^/\s@]{6,}@[^\s/]+")),
)

ASSIGNMENT_RE = re.compile(
    r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|private[_-]?key|password|passwd|bearer)\s*[:=]\s*['\"]?([A-Za-z0-9_+/=-]{24,})['\"]?"
)

PLACEHOLDER_SUBSTRINGS = (
    "example",
    "placeholder",
    "your_",
    "your-",
    "dummy",
    "sample",
    "changeme",
    "replace_me",
    "xxxx",
    "test_key",
    "fake_",
)


@dataclass(frozen=True, slots=True)
class ScrubResult:
    passed: bool
    reasons: tuple[str, ...]


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts: dict[str, int] = {}
    for ch in value:
        counts[ch] = counts.get(ch, 0) + 1
    length = float(len(value))
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def is_forbidden_path(path: Path) -> str | None:
    name_low = path.name.lower()
    if (
        (name_low in FORBIDDEN_FILENAMES or name_low.startswith(".env."))
        and not name_low.endswith((".example", ".template"))
    ):
        return f"forbidden_filename:{path.name}"
    if path.suffix.lower() in FORBIDDEN_EXTS:
        return f"forbidden_ext:{path.suffix.lower()}"
    return None


def _is_placeholder(candidate: str) -> bool:
    low = candidate.lower()
    if any(p in low for p in PLACEHOLDER_SUBSTRINGS):
        return True
    return len(set(candidate)) <= 4


def scrub_text(text: str, path: Path | None = None) -> ScrubResult:
    """Validate that a file path and content contain zero secrets."""
    reasons: list[str] = []
    if path is not None:
        bad_path = is_forbidden_path(path)
        if bad_path:
            reasons.append(bad_path)

    for rule_name, pattern in SECRET_REGEXES:
        for match in pattern.finditer(text):
            val = match.group(0)
            if not _is_placeholder(val):
                reasons.append(f"regex:{rule_name}")
                break

    for match in ASSIGNMENT_RE.finditer(text):
        val = match.group(1)
        if not _is_placeholder(val) and shannon_entropy(val) >= 3.9:
            reasons.append("high_entropy_secret_assignment")
            break

    dedup = tuple(dict.fromkeys(reasons))
    return ScrubResult(passed=(len(dedup) == 0), reasons=dedup)
