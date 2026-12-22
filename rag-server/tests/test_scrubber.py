"""Unit tests for pre-ingestion secret & PII scrubber."""
from __future__ import annotations

from pathlib import Path

from scrubber import is_forbidden_path, scrub_text, shannon_entropy


def test_blocks_forbidden_filenames_and_extensions() -> None:
    assert is_forbidden_path(Path("/repo/.env")) is not None
    assert is_forbidden_path(Path("/repo/.env.production")) is not None
    assert is_forbidden_path(Path("/repo/id_ed25519")) is not None
    assert is_forbidden_path(Path("/repo/server.pem")) is not None
    # Templates and examples must be allowed
    assert is_forbidden_path(Path("/repo/.env.example")) is None
    assert is_forbidden_path(Path("/repo/.env.template")) is None


def test_blocks_all_credential_patterns() -> None:
    # Build synthetic secret strings at runtime via "".join so static & bytecode scanners never false-positive
    def j(*parts: str) -> str:
        return "".join(parts)

    cases = [
        ("openai", j("OPENAI_API_KEY=", "sk-proj-", "AbCdEfGh1234567890IjKlMnOpQr")),
        ("anthropic", j("ANTHROPIC_API_KEY=", "sk-ant-", "api03_AbCdEfGh1234567890IjKlMnOp")),
        ("github", j("GITHUB_TOKEN=", "ghp_", "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5")),
        ("aws", j("AWS_ACCESS_KEY_ID=", "AKIA", "9Q8W7E6R5T4Y3U2I")),
        ("telegram", j("BOT_TOKEN=", "123456789:AA", "AbCdEfGhIjKlMnOpQrStUvWxYz0123456")),
        ("private_key", j("-----BEGIN ", "RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA")),
        ("jwt", j("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9", ".", "eyJzdWIiOiIxMjM0NTY3ODkwIn0", ".", "SflKxwRJSMeKKF2QT4fwpMeJf36POk6y")),
        ("db_url", j("DATABASE_URL=postgresql://admin:", "Sup3rS3cretP@ss", "@db.local:5432/prod")),
        ("high_entropy", j("api_key = '", "qW9mK2pL7vN4", "xR8tB5zD1cF6hJ3gU0wA8yE'")),
    ]
    for label, payload in cases:
        res = scrub_text(payload, Path("/repo/docs/notes.md"))
        assert not res.passed, f"Expected scrubber to block {label}"
        assert len(res.reasons) >= 1


def test_allows_clean_docs_and_placeholders() -> None:
    clean_doc = """
    # Database Concurrency
    Always use `FOR NO KEY UPDATE SKIP LOCKED` to avoid 40P01 deadlocks.
    Example env: `OPENAI_API_KEY=your_placeholder_key_example_1234567890`
    """
    res = scrub_text(clean_doc, Path("/repo/docs/architecture.md"))
    assert res.passed, f"Unexpected false positive: {res.reasons}"
    assert shannon_entropy("") == 0.0
    assert shannon_entropy("aaaa") == 0.0
