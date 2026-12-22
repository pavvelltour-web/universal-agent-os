"""Unit tests for structure-aware Markdown chunker & JSON schema compliance."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema
import pytest

from chunker import ChunkInput, build_chunks, detect_language

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "rag" / "chunk-manifest.schema.json"
VALIDATOR = jsonschema.Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))


def test_skill_card_remains_single_intact_chunk() -> None:
    skill_md = (
        "---\nname: sample-skill\ndescription: Demo skill card.\n---\n\n"
        "# Sample Skill\n\n## Step 1\nRun `pytest` and verify PostgreSQL RLS.\n"
    )
    chunks = build_chunks(
        ChunkInput(
            source_path="skills/sample-skill/SKILL.md",
            text=skill_md,
            doc_type="skill_card",
            confidentiality="universal",
            project_id=None,
            skill_id="sample-skill",
        )
    )
    assert len(chunks) == 1
    VALIDATOR.validate(chunks[0])
    assert chunks[0]["doc_type"] == "skill_card"
    assert chunks[0]["skill_id"] == "sample-skill"
    assert "postgresql" in chunks[0]["stacks"]


def test_fence_safe_heading_split_and_schema() -> None:
    doc = (
        "# Main Architecture\n\nIntro paragraph with enough text for indexing.\n\n"
        "```bash\n# Not a markdown heading inside bash fence\necho hello\n```\n\n"
        "## Security Gate\n\nRun gitleaks and semgrep before every pull request.\n"
    )
    chunks = build_chunks(
        ChunkInput(
            source_path="rules/demo.md",
            text=doc,
            doc_type="rule",
            confidentiality="universal",
            project_id=None,
        )
    )
    assert len(chunks) == 2
    for ch in chunks:
        VALIDATOR.validate(ch)
    assert "# Not a markdown heading inside bash fence" in chunks[0]["content"]
    assert "security" in chunks[1]["stacks"]


def test_project_internal_requires_project_id() -> None:
    with pytest.raises(ValueError, match="project_id is required"):
        build_chunks(
            ChunkInput(
                source_path="projects/x/spec.md",
                text="# Private Spec\n\nDetailed internal requirements for the project.",
                doc_type="project_topic",
                confidentiality="project_internal",
                project_id=None,
            )
        )


def test_language_detection() -> None:
    assert detect_language("Pure English engineering rules and tests.") == "en"
    assert detect_language("Полностью русская документация по архитектуре и тестам.") == "ru"
    assert detect_language("Hybrid RAG использует PostgreSQL, Qdrant и локальный Reranker для поиска.") == "mixed"
