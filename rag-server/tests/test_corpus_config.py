"""Unit tests for config-driven corpus discovery, secret-safe lessons, MCP JSON-RPC & HTTP security."""
from __future__ import annotations

import json
from pathlib import Path

from starlette.testclient import TestClient

import corpus
from corpus import load_project_doc_roots, normalize_skill_id, save_lesson_and_index
from server import TOOLS, _handle_jsonrpc, app


def test_load_project_doc_roots_from_json(tmp_path: Path) -> None:
    cfg = tmp_path / "projects.json"
    cfg.write_text(
        json.dumps({
            "projects": [
                {"project_id": "Demo-App", "root": "~/dev/demo-app", "max_depth": 4},
                {"project_id": "", "root": "/ignored"},
                {"project_id": "clamped", "root": str(tmp_path), "prefix": "/custom/pref/", "max_depth": 99},
            ]
        }),
        encoding="utf-8",
    )
    roots = load_project_doc_roots(cfg)
    assert len(roots) == 2
    assert roots[0].project_id == "demo-app"
    assert roots[0].prefix == "projects/demo-app"
    assert roots[0].max_depth == 4
    assert roots[1].prefix == "custom/pref"
    assert roots[1].max_depth == 10


def test_load_project_doc_roots_missing_returns_empty(tmp_path: Path) -> None:
    assert load_project_doc_roots(tmp_path / "does-not-exist.json") == ()


def test_normalize_skill_id_handles_uppercase_and_underscores() -> None:
    assert normalize_skill_id("My_Custom_Skill") == "my-custom-skill"
    assert normalize_skill_id("valid-skill-1") == "valid-skill-1"
    assert normalize_skill_id("___") is None
    assert normalize_skill_id("a") is None


def test_save_lesson_blocks_secret_before_touching_disk(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(corpus, "GLOBAL_MEMORY_ROOT", tmp_path / "global")
    secret_content = "".join(["Never commit key ", "sk-proj-", "AbCdEfGh1234567890IjKlMnOpQr"])

    class _FailIfCalledEngine:
        def index_document(self, *_a, **_kw):  # pragma: no cover
            raise AssertionError("index_document must not run when pre-write scrubber rejects")

    res = save_lesson_and_index(_FailIfCalledEngine(), "global", "Leaked key test", secret_content)  # type: ignore[arg-type]
    assert res["ok"] is False
    assert res["saved_to"] is None
    assert not (tmp_path / "global").exists()


def test_jsonrpc_protocol_and_schema_validation() -> None:
    init_resp = _handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "universal-agent-rag"

    assert _handle_jsonrpc({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None

    ping_resp = _handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "ping"})
    assert ping_resp == {"jsonrpc": "2.0", "id": 2, "result": {}}

    list_resp = _handle_jsonrpc({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
    assert list_resp is not None
    names = {t["name"] for t in list_resp["result"]["tools"]}
    assert names == {t["name"] for t in TOOLS}
    assert {"knowledge_search", "skill_lookup", "reindex_status", "save_lesson", "search_memory"} == names

    # Malformed JSON-RPC payloads return -32600 (never uncaught AttributeError/500)
    assert _handle_jsonrpc("not-an-object")["error"]["code"] == -32600  # type: ignore[index]
    assert _handle_jsonrpc({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": "bad"})["error"]["code"] == -32600  # type: ignore[index]

    # Schema validation rejects wrong argument types before hitting engine
    bad_args = _handle_jsonrpc({
        "jsonrpc": "2.0",
        "id": 6,
        "method": "tools/call",
        "params": {"name": "knowledge_search", "arguments": {"query": "x", "stacks": "python"}},
    })
    assert bad_args is not None and bad_args["result"]["isError"] is True

    unknown = _handle_jsonrpc({"jsonrpc": "2.0", "id": 4, "method": "nonexistent/method"})
    assert unknown is not None and unknown["error"]["code"] == -32601


def test_http_endpoint_blocks_csrf_origin_and_dns_rebinding() -> None:
    # Avoid lifespan startup (ONNX model load) while testing HTTP security guards
    client = TestClient(app, base_url="http://127.0.0.1:8765")

    # Reject text/plain browser CSRF simple request
    r_ct = client.post("/mcp", content='{"jsonrpc":"2.0","id":1,"method":"ping"}', headers={"Content-Type": "text/plain"})
    assert r_ct.status_code == 415

    # Reject cross-origin browser fetch
    r_origin = client.post(
        "/mcp",
        json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
        headers={"Origin": "https://evil.example"},
    )
    assert r_origin.status_code == 403

    # Reject DNS-rebinding Host header
    r_host = client.post(
        "/mcp",
        json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
        headers={"Host": "attacker.example:8765"},
    )
    assert r_host.status_code == 403

    # Valid localhost application/json request succeeds
    r_ok = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "ping"})
    assert r_ok.status_code == 200
    assert r_ok.json() == {"jsonrpc": "2.0", "id": 1, "result": {}}
