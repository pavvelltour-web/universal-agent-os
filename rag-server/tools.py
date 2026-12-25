"""MCP Tool Definitions, JSON Schema Validation & Dispatch (Pure Core + Thin Glue)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import jsonschema

from corpus import save_lesson_and_index

if TYPE_CHECKING:
    from engine import HybridRagEngine

TOOLS: list[dict[str, Any]] = [
    {
        "name": "knowledge_search",
        "description": (
            "Hybrid dense (multilingual ONNX) + BM25 + RRF + cross-encoder (bge-reranker-v2-m3-int8) "
            "search over Universal Agent OS rules, playbooks, postmortems, ADRs, project topics, and project docs. "
            "Omit project_id for universal knowledge only; pass exact project_id for isolated project_internal results."
        ),
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["query"],
            "properties": {
                "query": {"type": "string", "minLength": 2, "maxLength": 500},
                "stacks": {"type": "array", "items": {"type": "string"}},
                "doc_types": {"type": "array", "items": {"type": "string"}},
                "project_id": {"type": ["string", "null"]},
                "top_k": {"type": "integer", "minimum": 1, "maximum": 12, "default": 5},
            },
        },
    },
    {
        "name": "skill_lookup",
        "description": "Finds matching installed/custom skills and returns their intact SKILL.md trigger card plus relevant references.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["task_description"],
            "properties": {
                "task_description": {"type": "string", "minLength": 3, "maxLength": 500},
                "harness": {"type": "string", "enum": ["all", "antigravity", "claude-code", "codex"], "default": "all"},
                "top_k": {"type": "integer", "minimum": 1, "maximum": 8, "default": 3},
            },
        },
    },
    {
        "name": "reindex_status",
        "description": "Returns corpus stats (chunk count, indexed files, scopes, secret-scrub blocked files).",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "save_lesson",
        "description": "Save a concise, verified root cause, bug postmortem, or decision as Markdown and immediately index it into Hybrid RAG.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["project_id", "title", "content"],
            "properties": {
                "project_id": {"type": "string", "minLength": 1, "maxLength": 64, "description": "Project slug (e.g. 'my-saas-app') or 'global'."},
                "title": {"type": "string", "minLength": 3, "maxLength": 160},
                "content": {"type": "string", "minLength": 10, "maxLength": 4000},
                "tags": {"type": "string", "maxLength": 200, "default": ""},
            },
        },
    },
    {
        "name": "search_memory",
        "description": "Hybrid search focused on saved engineering lessons, bug postmortems, ADRs, and project topics.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["query"],
            "properties": {
                "query": {"type": "string", "minLength": 2, "maxLength": 500},
                "project_id": {"type": ["string", "null"]},
                "top_k": {"type": "integer", "minimum": 1, "maximum": 12, "default": 5},
            },
        },
    },
]

TOOL_VALIDATORS: dict[str, jsonschema.Draft202012Validator] = {
    t["name"]: jsonschema.Draft202012Validator(t["inputSchema"]) for t in TOOLS
}


def dispatch_tool(name: str, args: dict[str, Any], engine_factory: Callable[[], HybridRagEngine]) -> dict[str, Any]:
    """Validate tool inputSchema and execute the requested MCP tool."""
    validator = TOOL_VALIDATORS.get(name)
    if validator is None:
        raise ValueError(f"Unknown tool: {name}")
    if not isinstance(args, dict):
        raise ValueError("Tool arguments must be a JSON object")
    validator.validate(args)

    eng = engine_factory()
    if name == "knowledge_search":
        return eng.search(
            query=args["query"],
            stacks=args.get("stacks"),
            doc_types=args.get("doc_types"),
            project_id=args.get("project_id"),
            top_k=args.get("top_k", 5),
        )
    if name == "skill_lookup":
        harness = args.get("harness", "all")
        return eng.search(
            query=args["task_description"],
            doc_types=["skill_card", "skill_reference"],
            project_id=None,
            harnesses=[harness] if harness != "all" else None,
            top_k=args.get("top_k", 3),
        )
    if name == "reindex_status":
        return eng.status(check_stale=False)
    if name == "save_lesson":
        return save_lesson_and_index(
            eng,
            project_id=args["project_id"],
            title=args["title"],
            content=args["content"],
            tags=args.get("tags", ""),
        )
    if name == "search_memory":
        return eng.search(
            query=args["query"],
            doc_types=["postmortem", "adr", "project_topic"],
            project_id=args.get("project_id"),
            top_k=args.get("top_k", 5),
        )
    raise ValueError(f"Unknown tool: {name}")
