"""Unit tests for cross-platform non-destructive config merger."""
from __future__ import annotations

import importlib.util
import json
import tomllib
from pathlib import Path

MERGE_PATH = Path(__file__).resolve().parents[2] / "scripts" / "merge_configs.py"
SPEC = importlib.util.spec_from_file_location("merge_configs", MERGE_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def test_merge_codex_toml_places_1m_context_at_root_and_preserves_custom_sections() -> None:
    existing = (
        '  model = "gpt-6.2-sol"\n'
        '  model_context_window = 200000\n\n'
        '[profiles.custom]\n'
        'model = "gpt-6.2-sol"\n'
        'model_context_window = 200000\n\n'
        '[mcp_servers."universal-agent-rag"]\n'
        'url = "http://127.0.0.1:8765/mcp"\n\n'
        '[mcp_servers.context7] # live docs\n'
        'url = "https://mcp.context7.com/mcp"\n\n'
        '[projects."/demo/repo"]\n'
        'trust_level = "trusted"\n'
    )
    merged = MOD.merge_codex_toml_text(existing, include_rag=True)
    parsed = tomllib.loads(merged)

    assert parsed["model"] == "gpt-6.2-sol"
    assert parsed["model_context_window"] == 1_000_000
    assert parsed["model_auto_compact_token_limit"] == 900_000
    assert parsed["projects"]["/demo/repo"]["trust_level"] == "trusted"
    assert set(parsed["profiles"].keys()) >= {"fast", "worker", "builder", "critic", "custom"}
    assert "universal-agent-rag" in parsed["mcp_servers"]
    assert "context7" in parsed["mcp_servers"]
    for prof in parsed["profiles"].values():
        assert "model_context_window" not in prof


def test_merge_codex_toml_lite_skips_rag_mcp() -> None:
    merged = MOD.merge_codex_toml_text("", include_rag=False)
    parsed = tomllib.loads(merged)
    assert "universal-agent-rag" not in parsed.get("mcp_servers", {})
    assert "context7" in parsed["mcp_servers"]


def test_merge_json_configs_handles_bom_null_containers_and_backups(tmp_path: Path) -> None:
    mcp_file = tmp_path / "mcp_config.json"
    # Write UTF-8 with BOM and null mcpServers (real Windows edge case)
    mcp_file.write_bytes(b"\xef\xbb\xbf" + json.dumps({"mcpServers": None}).encode("utf-8"))

    MOD.merge_agy_mcp(mcp_file, include_rag=True)
    updated = json.loads(mcp_file.read_text(encoding="utf-8"))
    assert "universal-agent-rag" in updated["mcpServers"]
    assert "openaiDeveloperDocs" in updated["mcpServers"]
    assert any(p.name.startswith("mcp_config.json.bak-") for p in tmp_path.iterdir())


def test_render_service_template_escapes_xml_and_spaces(tmp_path: Path) -> None:
    tpl = tmp_path / "demo.plist.template"
    out = tmp_path / "demo.plist"
    tpl.write_text("<string>__RAG_DATA_DIR__</string>", encoding="utf-8")
    MOD.render_service_template(tpl, out, {"__RAG_DATA_DIR__": "/Users/A & B/agent-os"}, xml_mode=True)
    assert out.read_text(encoding="utf-8") == "<string>/Users/A &amp; B/agent-os</string>"
