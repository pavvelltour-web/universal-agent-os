"""Structure-Aware Markdown Chunker & Manifest Builder (Pure Functional Core).

Implements chunking rules from rag/RAG-ARCHITECTURE-BLUEPRINT.md and emits
payloads conforming to rag/chunk-manifest.schema.json.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_CHUNK_CHARS = 2200
OVERLAP_CHARS = 220
MAX_SKILL_CARD_CHARS = 11500
VALID_STACKS = frozenset({
    "universal", "typescript", "react", "react-native", "nestjs", "nextjs",
    "python", "go", "rust", "kotlin", "swift", "postgresql", "postgis",
    "security", "devops", "rag", "dashboard-ui",
})

STACK_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("postgresql", ("postgres", "postgresql", "pgvector", "rls", "40p01", "sqlstate", "for no key update", "savepoint", "migration")),
    ("postgis", ("postgis", "st_covers", "st_dwithin", "gist", "antimeridian", "coarsen")),
    ("typescript", ("typescript", "tsconfig", "node.js", "timingsafeequal", "base64url", "knip", "jscpd", "eslint")),
    ("nestjs", ("nestjs", "onmoduledestroy", "@get", "@post")),
    ("nextjs", ("next.js", "nextjs", "app router", "server actions", "vercel")),
    ("react", ("react", "useeffect", "exhaustive-deps", "jsx", "tsx")),
    ("react-native", ("react-native", "react native", "js-to-native")),
    ("python", ("python", "fastapi", "pydantic", "ruff", "pytest", "mypy", "uv ", "aiogram", "sqlite")),
    ("go", ("golang", "golangci-lint", "govulncheck", "goroutine", "errgroup")),
    ("rust", ("cargo clippy", "cargo audit", "rustfmt", "tokio::")),
    ("kotlin", ("kotlin", "ktlint", "detekt", "coroutinescope")),
    ("swift", ("swift", "swiftlint", "@mainactor", "keychain")),
    ("security", ("gitleaks", "semgrep", "owasp", "ssrf", "idor", "csrf", "hkdf", "hmac", "aes-256-gcm", "base64url", "64:ff9b")),
    ("devops", ("github actions", "actionlint", "git archive", "symlink", "systemd", "pg_dump", "nginx", "docker", "ci/cd")),
    ("rag", ("qdrant", "bge-m3", "reranker", "bm25", "rrf", "chunk_manifest", "secret scrubber", "rag")),
    ("dashboard-ui", ("dashboard", "tabular-nums", "kpi", "wcag", "sparkline", "chart", "ux states", "minierp")),
)


@dataclass(frozen=True, slots=True)
class ChunkInput:
    source_path: str
    text: str
    doc_type: str
    confidentiality: str
    project_id: str | None
    skill_id: str | None = None
    harnesses: tuple[str, ...] = ("all",)
    trust_level: str = "curated_internal"
    explicit_stacks: tuple[str, ...] = ()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def detect_language(text: str) -> str:
    cyr = len(re.findall(r"[А-Яа-яЁё]", text))
    lat = len(re.findall(r"[A-Za-z]", text))
    if cyr > 20 and lat > 20:
        return "mixed"
    if cyr > lat:
        return "ru"
    return "en"


def infer_stacks(source_path: str, text: str, explicit: tuple[str, ...]) -> list[str]:
    found: set[str] = {s for s in explicit if s in VALID_STACKS}
    hay = f"{source_path}\n{text[:3000]}".lower()
    for stack, keywords in STACK_KEYWORDS:
        if any(k in hay for k in keywords):
            found.add(stack)
    found.add("universal")
    return sorted(found)


def _split_sections_fence_safe(text: str) -> list[tuple[list[str], str]]:
    """Split markdown on H1-H3 headings without breaking fenced code blocks."""
    lines = text.replace("\r\n", "\n").splitlines()
    sections: list[tuple[list[str], str]] = []
    h_stack: list[tuple[int, str]] = []
    buf: list[str] = []
    in_fence = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            buf.append(line)
            continue

        heading_match = None if in_fence else re.match(r"^(#{1,3})\s+(.+?)\s*$", line)
        if heading_match:
            body = "\n".join(buf).strip()
            if body:
                path = [h for _, h in h_stack] or ["Overview"]
                sections.append((path, body))
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()[:120]
            h_stack = [(lvl, t) for lvl, t in h_stack if lvl < level]
            h_stack.append((level, title))
            buf = [line]
        else:
            buf.append(line)

    tail = "\n".join(buf).strip()
    if tail:
        path = [h for _, h in h_stack] or ["Overview"]
        sections.append((path, tail))
    return sections


def _split_long_section(body: str) -> list[str]:
    """Split an oversize section on blank lines without splitting code fences or tables."""
    if len(body) <= MAX_CHUNK_CHARS:
        return [body]

    blocks: list[str] = []
    cur: list[str] = []
    in_fence = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith(("```", "~~~")):
            in_fence = not in_fence
            cur.append(line)
            continue
        if not in_fence and not s and cur and not cur[-1].strip().startswith("|"):
            blocks.append("\n".join(cur))
            cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append("\n".join(cur))

    pieces: list[str] = []
    acc = ""
    for blk in blocks:
        candidate = f"{acc}\n\n{blk}".strip() if acc else blk
        if len(candidate) <= MAX_CHUNK_CHARS:
            acc = candidate
        else:
            if acc:
                pieces.append(acc)
            if len(blk) <= MAX_CHUNK_CHARS:
                tail = acc[-OVERLAP_CHARS:].strip() if acc and not blk.lstrip().startswith(("```", "|")) else ""
                acc = f"{tail}\n\n{blk}".strip() if tail and len(tail) + len(blk) + 2 <= MAX_CHUNK_CHARS else blk
            else:
                for i in range(0, len(blk), MAX_CHUNK_CHARS):
                    pieces.append(blk[i : i + MAX_CHUNK_CHARS])
                acc = ""
    if acc:
        pieces.append(acc)
    return [p for p in pieces if len(p.strip()) >= 20]


def build_chunks(inp: ChunkInput, updated_at: str | None = None) -> list[dict[str, Any]]:
    """Produce schema-compliant chunk dicts from a single source document."""
    norm_text = inp.text.replace("\r\n", "\n").strip()
    if len(norm_text) < 20:
        return []

    source_hash = sha256_text(norm_text)
    ts = updated_at or dt.datetime.now(dt.UTC).isoformat()
    conf = inp.confidentiality
    proj_id = inp.project_id if conf == "project_internal" else None
    if conf == "project_internal" and not proj_id:
        raise ValueError(f"project_id is required for project_internal source: {inp.source_path}")

    if inp.doc_type == "skill_card":
        heading_path = [f"Skill: {inp.skill_id or Path(inp.source_path).parent.name}"]
        prefix = f"[Skill: {inp.skill_id or 'unknown'} | {inp.source_path}]\n"
        body = (prefix + norm_text)[:MAX_SKILL_CARD_CHARS]
        cid = hashlib.sha256(f"{inp.source_path}:0:{source_hash[:12]}".encode()).hexdigest()[:32]
        return [{
            "chunk_id": cid,
            "doc_type": "skill_card",
            "source_path": inp.source_path,
            "source_hash": source_hash,
            "heading_path": heading_path,
            "stacks": infer_stacks(inp.source_path, norm_text, inp.explicit_stacks),
            "harnesses": list(inp.harnesses),
            "skill_id": inp.skill_id,
            "severity": None,
            "confidentiality": conf,
            "project_id": proj_id,
            "trust_level": inp.trust_level,
            "language": detect_language(norm_text),
            "updated_at": ts,
            "content": body,
        }]

    sections = _split_sections_fence_safe(norm_text)
    chunks: list[dict[str, Any]] = []
    idx = 0
    for heading_path, sec_body in sections:
        for piece in _split_long_section(sec_body):
            crumb = " > ".join(heading_path)
            if proj_id:
                prefix = f"[Project: {proj_id} | {inp.source_path} > {crumb}]\n"
            elif inp.skill_id:
                prefix = f"[Skill: {inp.skill_id} | {inp.source_path} > {crumb}]\n"
            else:
                prefix = f"[{inp.source_path} > {crumb}]\n"
            full_content = (prefix + piece)[:11800]
            if len(full_content) < 20:
                continue
            cid = hashlib.sha256(f"{inp.source_path}:{idx}:{source_hash[:12]}".encode()).hexdigest()[:32]
            chunks.append({
                "chunk_id": cid,
                "doc_type": inp.doc_type,
                "source_path": inp.source_path,
                "source_hash": source_hash,
                "heading_path": heading_path,
                "stacks": infer_stacks(inp.source_path, piece, inp.explicit_stacks),
                "harnesses": list(inp.harnesses),
                "skill_id": inp.skill_id,
                "severity": None,
                "confidentiality": conf,
                "project_id": proj_id,
                "trust_level": inp.trust_level,
                "language": detect_language(piece),
                "updated_at": ts,
                "content": full_content,
            })
            idx += 1
    return chunks
