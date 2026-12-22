#!/usr/bin/env python3
"""Universal Agent RAG — Shared Local Streamable HTTP MCP Daemon & CLI.

Serves Antigravity, OpenAI Codex, and Claude Code concurrently over
http://127.0.0.1:8765/mcp with ONE warm set of ONNX models in RAM and zero
Qdrant lock contention (Windows, macOS, Linux/WSL).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

import jsonschema
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from corpus import index_all_project_docs, index_universal_core, save_lesson_and_index

if TYPE_CHECKING:
    from engine import HybridRagEngine

HOST = os.environ.get("RAG_HOST", "127.0.0.1")
PORT = int(os.environ.get("RAG_PORT", "8765"))
ALLOWED_HOSTS = frozenset({"127.0.0.1", "localhost", "[::1]", "::1", HOST})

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

_TOOL_VALIDATORS: dict[str, jsonschema.Draft202012Validator] = {
    t["name"]: jsonschema.Draft202012Validator(t["inputSchema"]) for t in TOOLS
}

_ENGINE: HybridRagEngine | None = None


def get_engine() -> HybridRagEngine:
    global _ENGINE
    if _ENGINE is None:
        from engine import HybridRagEngine

        _ENGINE = HybridRagEngine()
        _ENGINE.warmup()
    return _ENGINE


def _extract_hostname(host_header: str) -> str:
    raw = host_header.strip().lower()
    if raw.startswith("["):
        end = raw.find("]")
        return raw[: end + 1] if end != -1 else raw
    return raw.split(":", 1)[0]


def _validate_local_http_security(request: Request, require_json_ct: bool = False) -> JSONResponse | None:
    """Enforce MCP Streamable HTTP DNS-rebinding & browser-CSRF protection on localhost."""
    host = _extract_hostname(request.headers.get("host", ""))
    if host not in ALLOWED_HOSTS:
        return JSONResponse({"error": "Forbidden host header"}, status_code=403)

    origin = request.headers.get("origin")
    if origin:
        parsed = urlparse(origin)
        origin_host = (parsed.hostname or "").lower()
        if parsed.scheme not in {"http", "https"} or origin_host not in {"127.0.0.1", "localhost", "::1"}:
            return JSONResponse({"error": "Forbidden origin"}, status_code=403)

    if require_json_ct:
        ct = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if ct != "application/json":
            return JSONResponse(
                {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Content-Type must be application/json"}},
                status_code=415,
            )
    return None


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    validator = _TOOL_VALIDATORS.get(name)
    if validator is None:
        raise ValueError(f"Unknown tool: {name}")
    if not isinstance(args, dict):
        raise ValueError("Tool arguments must be a JSON object")
    validator.validate(args)

    eng = get_engine()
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


def _handle_jsonrpc(msg: Any) -> dict[str, Any] | None:
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    req_id = msg.get("id")
    method = msg.get("method")
    if not isinstance(method, str):
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32600, "message": "Invalid Request: missing method"}}
    raw_params = msg.get("params")
    if raw_params is None:
        params: dict[str, Any] = {}
    elif isinstance(raw_params, dict):
        params = raw_params
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32600, "message": "Invalid Request: params must be an object"}}

    if req_id is None and method.startswith("notifications/"):
        return None
    if method == "initialize":
        ver = params.get("protocolVersion") if isinstance(params.get("protocolVersion"), str) else "2025-03-26"
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": ver,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "universal-agent-rag", "version": "1.1.0"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": []}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": []}}
    if method == "tools/call":
        try:
            tool_name = params.get("name", "")
            tool_args = params.get("arguments")
            if tool_args is None:
                tool_args = {}
            res = _dispatch_tool(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}],
                    "isError": False,
                },
            }
        except (KeyError, ValueError, TypeError, OSError, RuntimeError, jsonschema.ValidationError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


async def mcp_endpoint(request: Request) -> Response:
    err = _validate_local_http_security(request, require_json_ct=(request.method == "POST"))
    if err is not None:
        return err
    if request.method == "DELETE":
        return Response(status_code=204)
    try:
        body = await request.json()
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError):
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}, status_code=400)

    if isinstance(body, list):
        if not body:
            return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Empty batch"}}, status_code=400)
        replies = []
        for item in body:
            out = await asyncio.to_thread(_handle_jsonrpc, item)
            if out is not None:
                replies.append(out)
        return Response(status_code=202) if not replies else JSONResponse(replies)

    reply = await asyncio.to_thread(_handle_jsonrpc, body)
    if reply is None:
        return Response(status_code=202)
    return JSONResponse(reply)


async def health_endpoint(request: Request) -> JSONResponse:
    err = _validate_local_http_security(request, require_json_ct=False)
    if err is not None:
        return err
    st = await asyncio.to_thread(lambda: get_engine().status(check_stale=False))
    return JSONResponse({"ok": True, **st})


@asynccontextmanager
async def lifespan(_app: Starlette):
    await asyncio.to_thread(get_engine)
    yield
    if _ENGINE is not None:
        _ENGINE.close()


app = Starlette(
    routes=[
        Route("/mcp", mcp_endpoint, methods=["POST", "DELETE"]),
        Route("/health", health_endpoint, methods=["GET"]),
    ],
    lifespan=lifespan,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="universal-agent-rag Hybrid MCP server")
    parser.add_argument("--serve", action="store_true", help="Run Streamable HTTP MCP daemon")
    parser.add_argument("--index-core", action="store_true", help="Index universal-agent-os, custom-skills, and project-memory topics")
    parser.add_argument("--index-projects", action="store_true", help="Index project docs configured in projects.json")
    parser.add_argument("--project", type=str, default=None, help="Restrict --index-projects to one project_id")
    parser.add_argument("--status", action="store_true", help="Print corpus status (including stale check)")
    args = parser.parse_args()

    if args.index_core or args.index_projects or args.status:
        from engine import HybridRagEngine

        eng = HybridRagEngine()
        try:
            if args.index_core:
                print("INDEX_CORE:", json.dumps(index_universal_core(eng), ensure_ascii=False))
            if args.index_projects:
                print("INDEX_PROJECTS:", json.dumps(index_all_project_docs(eng, args.project), ensure_ascii=False))
            if args.status:
                print("STATUS:", json.dumps(eng.status(check_stale=True), ensure_ascii=False, indent=2))
        finally:
            eng.close()
        return

    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT, log_level="info")


if __name__ == "__main__":
    main()
