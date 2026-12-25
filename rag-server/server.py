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
import threading
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

import jsonschema
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from corpus import index_all_project_docs, index_universal_core
from tools import TOOLS, dispatch_tool

if TYPE_CHECKING:
    from engine import HybridRagEngine

HOST = os.environ.get("RAG_HOST", "127.0.0.1")
PORT = int(os.environ.get("RAG_PORT", "8765"))
ALLOWED_HOSTS = frozenset({"127.0.0.1", "localhost", "[::1]", "::1", HOST})

_ENGINE: HybridRagEngine | None = None
_ENGINE_LOCK = threading.Lock()


def get_engine() -> HybridRagEngine:
    global _ENGINE
    if _ENGINE is None:
        with _ENGINE_LOCK:
            if _ENGINE is None:
                from engine import HybridRagEngine

                eng = HybridRagEngine()
                eng.warmup()
                _ENGINE = eng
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
                "serverInfo": {"name": "universal-agent-rag", "version": "1.2.0"},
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
            res = dispatch_tool(tool_name, {} if tool_args is None else tool_args, get_engine)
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
    return Response(status_code=202) if reply is None else JSONResponse(reply)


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
