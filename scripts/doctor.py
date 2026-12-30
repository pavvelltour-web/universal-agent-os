#!/usr/bin/env python3
"""Cross-platform Doctor & Healthcheck CLI for Universal Agent OS.

Zero third-party dependencies (Python 3.10+ stdlib only). Works identically on
Windows, macOS, and Linux/WSL.
"""
from __future__ import annotations

import json
import os
import platform
import re
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path

HOME = Path.home()
REPO_ROOT = Path(__file__).resolve().parent.parent


def _status_line(icon: str, label: str, detail: str) -> None:
    print(f"  [{icon:4s}] {label:<28s} {detail}")


def check_cli_tools() -> None:
    print("\n=== 1. Environment & Recommended CLIs ===")
    print(f"  OS: {platform.system()} {platform.release()} ({platform.machine()}) | Python: {platform.python_version()}")
    tools = [
        ("git", "Required (Git hygiene & .git/info/exclude)"),
        ("node", "Recommended (runs scripts/validate-pack.mjs)"),
        ("uv", "Recommended for Full Profile (fast Python venvs)"),
        ("codex", "OpenAI Codex CLI"),
        ("claude", "Anthropic Claude Code CLI"),
        ("rg", "Layer 4 fast search (ripgrep)"),
        ("graphify", "Layer 1 AST Code GraphRAG (0 LLM tokens)"),
        ("gitleaks", "Security gate: secret scanning"),
        ("semgrep", "Security gate: SAST"),
        ("actionlint", "Security gate: GitHub Actions lint"),
        ("ruff", "Python fast linter"),
    ]
    for name, desc in tools:
        loc = shutil.which(name)
        _status_line("OK" if loc else "MISS", name, loc if loc else f"not found ({desc})")


def check_antigravity() -> None:
    print("\n=== 2. Google Antigravity Plugin & MCP ===")
    plugin_dir = HOME / ".gemini" / "config" / "plugins" / "universal-agent-os"
    rule_file = plugin_dir / "rules" / "AGENTS.md"
    hook_file = plugin_dir / "hooks" / "safety_guard.py"
    skills_dir = plugin_dir / "skills"
    if rule_file.exists():
        sz = rule_file.stat().st_size
        _status_line("OK" if sz <= 24_000 else "WARN", "Antigravity L0 Router", f"{rule_file} ({sz} bytes <= 24 KB)")
    else:
        _status_line("MISS", "Antigravity L0 Router", f"missing {rule_file}")

    if skills_dir.exists():
        count = sum(1 for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists())
        _status_line("OK", "Antigravity Skills", f"{count} skills discovered")
    else:
        _status_line("MISS", "Antigravity Skills", f"missing {skills_dir}")

    _status_line("OK" if hook_file.exists() else "WARN", "PreToolUse Safety Guard", str(hook_file) if hook_file.exists() else "not installed")

    mcp_path = HOME / ".gemini" / "antigravity" / "mcp_config.json"
    if mcp_path.exists():
        try:
            data = json.loads(mcp_path.read_text(encoding="utf-8"))
            names = sorted((data.get("mcpServers") or {}).keys())
            _status_line("OK", "Antigravity mcp_config.json", ", ".join(names) or "(empty)")
        except json.JSONDecodeError as exc:
            _status_line("FAIL", "Antigravity mcp_config.json", f"INVALID JSON: {exc}")
    else:
        _status_line("MISS", "Antigravity mcp_config.json", f"missing {mcp_path}")


def check_roles(path: Path, raw: str) -> None:
    from codex_roles import install_roles

    try:
        report = install_roles(path, raw, True)
    except (OSError, ValueError, KeyError, TypeError):
        _status_line("WARN", "Codex roles", "Unable to read profiles or role files.")
        return
    _status_line("OK" if report == "Codex roles: 5 unchanged" else "WARN", "Codex roles", report)


def check_codex() -> None:
    print("\n=== 3. OpenAI Codex Config, 1M Context & Profiles ===")
    agents_md = HOME / ".codex" / "AGENTS.md"
    _status_line("OK" if agents_md.exists() else "MISS", "Codex ~/.codex/AGENTS.md", str(agents_md) if agents_md.exists() else "missing")

    cfg_path = HOME / ".codex" / "config.toml"
    if not cfg_path.exists():
        _status_line("MISS", "Codex config.toml", f"missing {cfg_path}")
        return

    raw = cfg_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    first_sec = re.search(r"(?m)^\s*\[", raw)
    root_part = raw[: first_sec.start()] if first_sec else raw
    rest_part = raw[first_sec.start() :] if first_sec else ""

    cw_match = re.search(r"(?m)^model_context_window\s*=\s*(\d+)", root_part)
    ac_match = re.search(r"(?m)^model_auto_compact_token_limit\s*=\s*(\d+)", root_part)
    bad_nested = re.search(r"(?m)^model_context_window\s*=", rest_part)

    if bad_nested:
        _status_line("FAIL", "Codex 1M Context Placement", "model_context_window found inside a [section]! Move to root top-level.")
    elif cw_match and int(cw_match.group(1)) >= 1_000_000:
        ac = ac_match.group(1) if ac_match else "unset"
        _status_line("OK", "Codex Root Context Window", f"cw={cw_match.group(1)} | auto_compact={ac}")
    else:
        _status_line("WARN", "Codex Root Context Window", "stock default (run install script to set 1M / 900k)")

    check_roles(cfg_path, raw)
    profiles = re.findall(r"(?m)^\[profiles\.([A-Za-z0-9_-]+)\]", raw)
    _status_line("OK" if profiles else "WARN", "Codex Profiles", ", ".join(profiles) if profiles else "none configured")


def check_claude() -> None:
    print("\n=== 4. Anthropic Claude Code ===")
    claude_md = HOME / ".claude" / "CLAUDE.md"
    _status_line("OK" if claude_md.exists() else "MISS", "Claude ~/.claude/CLAUDE.md", str(claude_md) if claude_md.exists() else "missing")
    skills_dir = HOME / ".claude" / "skills"
    if skills_dir.exists():
        count = sum(1 for d in skills_dir.iterdir() if d.is_dir() and (d / "SKILL.md").exists())
        _status_line("OK", "Claude Skills", f"{count} skills discovered")
    else:
        _status_line("MISS", "Claude Skills", f"missing {skills_dir}")


def check_rag_health() -> None:
    print("\n=== 5. Local Hybrid RAG MCP Server (Optional Full Profile) ===")
    port = int(os.environ.get("RAG_PORT", "8765"))
    url = f"http://127.0.0.1:{port}/health"
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=3) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        ms = int((time.perf_counter() - t0) * 1000)
        _status_line(
            "OK",
            "RAG Daemon /health",
            f"{ms}ms | chunks={payload.get('total_chunks')} | files={payload.get('indexed_files')} | providers={payload.get('providers')}",
        )
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        _status_line("INFO", "RAG Daemon /health", f"not running on 127.0.0.1:{port} (expected in Lite profile)")


def main() -> None:
    print(f"Universal Agent OS Doctor — Repo: {REPO_ROOT}")
    check_cli_tools()
    check_antigravity()
    check_codex()
    check_claude()
    check_rag_health()
    print("\nDone.")


if __name__ == "__main__":
    main()
