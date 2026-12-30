#!/usr/bin/env python3
"""Cross-platform non-destructive config merger & service template renderer.

Zero third-party dependencies (Python 3.10+ stdlib only). Always creates a
timestamped backup before mutating any existing config file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None

CODEX_PROFILES: dict[str, str] = {
    "fast": '[profiles.fast]\nmodel = "gpt-6-luna"\nmodel_reasoning_effort = "medium"\nmodel_reasoning_summary = "concise"\n',
    "worker": '[profiles.worker]\nmodel = "gpt-6.1-terra"\nmodel_reasoning_effort = "high"\nmodel_reasoning_summary = "concise"\n',
    "builder": '[profiles.builder]\nmodel = "gpt-6.2-sol"\nmodel_reasoning_effort = "high"\nmodel_reasoning_summary = "concise"\n',
    "critic": '[profiles.critic]\nmodel = "gpt-6.3-astra"\nmodel_reasoning_effort = "xhigh"\nmodel_reasoning_summary = "detailed"\n',
}

CODEX_MCPS: dict[str, str] = {
    "universal-agent-rag": '[mcp_servers.universal-agent-rag]\nurl = "http://127.0.0.1:8765/mcp"\n',
    "context7": '[mcp_servers.context7]\nurl = "https://mcp.context7.com/mcp"\n',
    "openaiDeveloperDocs": '[mcp_servers.openaiDeveloperDocs]\nurl = "https://developers.openai.com/mcp"\n',
}


def backup_file(path: Path) -> Path | None:
    if not path.exists():
        return None
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    bak = path.with_name(f"{path.name}.bak-{ts}")
    shutil.copy2(path, bak)
    return bak


def _has_toml_table(text: str, parent: str, child: str) -> bool:
    pat = re.compile(
        rf"""(?m)^\s*\[\s*["']?{re.escape(parent)}["']?\s*\.\s*["']?{re.escape(child)}["']?\s*\]\s*(?:#.*)?$"""
    )
    return pat.search(text) is not None


def _strip_profile_context_overrides(rest_part: str) -> str:
    """Remove misplaced model_context_window/auto_compact keys inside [profiles.*] blocks."""
    out_lines: list[str] = []
    in_profile = False
    for line in rest_part.splitlines(keepends=True):
        sec_m = re.match(r"^\s*\[([^\]]+)\]", line)
        if sec_m:
            header = sec_m.group(1).strip().strip('"').strip("'")
            in_profile = header.startswith("profiles.")
            out_lines.append(line)
            continue
        if in_profile and re.match(r"^\s*(?:model_context_window|model_auto_compact_token_limit)\s*=", line):
            continue
        out_lines.append(line)
    return "".join(out_lines)


def merge_codex_toml_text(original: str, include_rag: bool = True) -> str:
    """Ensure 1M context window sits at ROOT top-level + add missing profiles & MCPs."""
    text = original.lstrip("\ufeff").replace("\r\n", "\n")
    first_section = re.search(r"(?m)^\s*\[", text)
    split_at = first_section.start() if first_section else len(text)
    root_part = text[:split_at]
    rest_part = _strip_profile_context_overrides(text[split_at:])

    def _ensure_root_key(src: str, key: str, value_literal: str, force_update: bool = False) -> str:
        pat = re.compile(rf"(?m)^\s*{re.escape(key)}\s*=\s*[^\n]+$")
        if pat.search(src):
            return pat.sub(f"{key} = {value_literal}", src, count=1) if force_update else src
        sep = "" if (not src or src.endswith("\n")) else "\n"
        return f"{src}{sep}{key} = {value_literal}\n"

    root_part = _ensure_root_key(root_part, "model", '"gpt-6.2-sol"', force_update=False)
    root_part = _ensure_root_key(root_part, "model_reasoning_effort", '"high"', force_update=False)
    root_part = _ensure_root_key(root_part, "model_context_window", "1000000", force_update=True)
    root_part = _ensure_root_key(root_part, "model_auto_compact_token_limit", "900000", force_update=True)
    root_part = _ensure_root_key(root_part, "tool_output_token_limit", "16000", force_update=False)

    combined = root_part.rstrip() + ("\n\n" + rest_part.lstrip() if rest_part.strip() else "\n")
    if not combined.endswith("\n"):
        combined += "\n"

    for name, block in CODEX_PROFILES.items():
        if not _has_toml_table(combined, "profiles", name):
            combined = combined.rstrip() + "\n\n" + block

    for name, block in CODEX_MCPS.items():
        if name == "universal-agent-rag" and not include_rag:
            continue
        if not _has_toml_table(combined, "mcp_servers", name):
            combined = combined.rstrip() + "\n\n" + block

    if tomllib is not None:
        tomllib.loads(combined)
    return combined


def merge_codex_config(path: Path, include_rag: bool = True, dry_run: bool = False) -> str:
    from codex_roles import install_roles

    existing = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    merged = merge_codex_toml_text(existing, include_rag=include_rag)
    if dry_run:
        return f"[dry-run] {path}\n{install_roles(path, merged, True)}"
    path.parent.mkdir(parents=True, exist_ok=True)
    status = f"unchanged {path}"
    if existing != merged:
        bak = backup_file(path)
        path.write_text(merged, encoding="utf-8", newline="\n")
        status = f"updated {path}" + (f" (backup: {bak.name})" if bak else "")
    return f"{status}\n{install_roles(path, merged, False)}"


def _load_json_dict(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise TypeError(f"Expected JSON object in {path}")
    return data


def _ensure_dict_field(data: dict[str, Any], key: str) -> dict[str, Any]:
    val = data.get(key)
    if not isinstance(val, dict):
        val = {}
        data[key] = val
    return val


def _ensure_list_field(data: dict[str, Any], key: str) -> list[Any]:
    val = data.get(key)
    if not isinstance(val, list):
        val = []
        data[key] = val
    return val


def merge_agy_mcp(path: Path, include_rag: bool = True, dry_run: bool = False) -> str:
    data = _load_json_dict(path)
    servers = _ensure_dict_field(data, "mcpServers")
    if include_rag and "universal-agent-rag" not in servers:
        servers["universal-agent-rag"] = {"serverUrl": "http://127.0.0.1:8765/mcp"}
    if "openaiDeveloperDocs" not in servers:
        servers["openaiDeveloperDocs"] = {"serverUrl": "https://developers.openai.com/mcp"}
    if dry_run:
        return f"[dry-run] would update {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    bak = backup_file(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"updated {path}" + (f" (backup: {bak.name})" if bak else "")


def merge_agy_skills(path: Path, skill_paths: list[str], dry_run: bool = False) -> str:
    data = _load_json_dict(path)
    entries = _ensure_list_field(data, "entries")
    existing = {e.get("path") for e in entries if isinstance(e, dict)}
    for sp in skill_paths:
        if sp not in existing:
            entries.append({"path": sp})
    if dry_run:
        return f"[dry-run] would update {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    bak = backup_file(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"updated {path}" + (f" (backup: {bak.name})" if bak else "")


def merge_claude_mcp(path: Path, include_rag: bool = True, dry_run: bool = False) -> str:
    data = _load_json_dict(path)
    servers = _ensure_dict_field(data, "mcpServers")
    if include_rag and "universal-agent-rag" not in servers:
        servers["universal-agent-rag"] = {"type": "http", "url": "http://127.0.0.1:8765/mcp"}
    if "context7" not in servers:
        servers["context7"] = {"type": "http", "url": "https://mcp.context7.com/mcp"}
    if "openaiDeveloperDocs" not in servers:
        servers["openaiDeveloperDocs"] = {"type": "http", "url": "https://developers.openai.com/mcp"}
    if dry_run:
        return f"[dry-run] would update {path}"
    path.parent.mkdir(parents=True, exist_ok=True)
    bak = backup_file(path)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"updated {path}" + (f" (backup: {bak.name})" if bak else "")


def render_service_template(
    template_path: Path,
    output_path: Path,
    replacements: dict[str, str],
    xml_mode: bool = False,
) -> str:
    text = template_path.read_text(encoding="utf-8")
    for token, value in replacements.items():
        safe_val = xml_escape(value) if xml_mode else value.replace("\\", "\\\\").replace('"', '\\"')
        text = text.replace(token, safe_val)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text, encoding="utf-8", newline="\n")
    return f"rendered {output_path}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Non-destructive config merger for Universal Agent OS")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_codex = sub.add_parser("codex")
    p_codex.add_argument("--path", required=True)
    p_codex.add_argument("--with-rag", action="store_true")
    p_codex.add_argument("--dry-run", action="store_true")

    sub.add_parser("remove-roles").add_argument("--path", required=True)

    p_agy_mcp = sub.add_parser("agy-mcp")
    p_agy_mcp.add_argument("--path", required=True)
    p_agy_mcp.add_argument("--with-rag", action="store_true")
    p_agy_mcp.add_argument("--dry-run", action="store_true")

    p_agy_sk = sub.add_parser("agy-skills")
    p_agy_sk.add_argument("--path", required=True)
    p_agy_sk.add_argument("--skill-path", action="append", default=[])
    p_agy_sk.add_argument("--dry-run", action="store_true")

    p_claude = sub.add_parser("claude-mcp")
    p_claude.add_argument("--path", required=True)
    p_claude.add_argument("--with-rag", action="store_true")
    p_claude.add_argument("--dry-run", action="store_true")

    p_svc = sub.add_parser("render-service")
    p_svc.add_argument("--template", required=True)
    p_svc.add_argument("--output", required=True)
    p_svc.add_argument("--venv-python", required=True)
    p_svc.add_argument("--rag-server-dir", required=True)
    p_svc.add_argument("--agent-os-root", required=True)
    p_svc.add_argument("--rag-data-dir", required=True)
    p_svc.add_argument("--xml", action="store_true")

    args = parser.parse_args()
    if args.cmd == "codex":
        print(merge_codex_config(Path(args.path).expanduser(), include_rag=args.with_rag, dry_run=args.dry_run))
    elif args.cmd == "remove-roles":
        from codex_roles import remove_roles

        print(remove_roles(Path(args.path).expanduser(), False))
    elif args.cmd == "agy-mcp":
        print(merge_agy_mcp(Path(args.path).expanduser(), include_rag=args.with_rag, dry_run=args.dry_run))
    elif args.cmd == "agy-skills":
        print(merge_agy_skills(Path(args.path).expanduser(), args.skill_path, dry_run=args.dry_run))
    elif args.cmd == "claude-mcp":
        print(merge_claude_mcp(Path(args.path).expanduser(), include_rag=args.with_rag, dry_run=args.dry_run))
    elif args.cmd == "render-service":
        print(
            render_service_template(
                Path(args.template).expanduser(),
                Path(args.output).expanduser(),
                {
                    "__VENV_PYTHON__": args.venv_python,
                    "__RAG_SERVER_DIR__": args.rag_server_dir,
                    "__AGENT_OS_ROOT__": args.agent_os_root,
                    "__RAG_DATA_DIR__": args.rag_data_dir,
                },
                xml_mode=args.xml,
            )
        )


if __name__ == "__main__":
    main()
