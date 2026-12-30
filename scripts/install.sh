#!/usr/bin/env bash
set -euo pipefail

# Universal Agent OS — Cross-Platform Installer for macOS (Bash 3.2+), Linux, and WSL2.
# Supports Lite (Rules + Playbooks + 10 Skills + Safety Hook + 1M Codex) and
# Full (+ Local Hybrid RAG MCP daemon with systemd/launchd auto-start).

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_OS_ROOT="${AGENT_OS_ROOT:-$HOME/agent-os}"
RAG_DATA_DIR="${RAG_DATA_DIR:-$AGENT_OS_ROOT/rag-data}"
PROFILE="lite"
TARGETS="all"
USE_GPU="0"
SKIP_CODEX_CONFIG="0"
DRY_RUN="0"

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Options:
  --profile lite|full          Install Lite (rules/skills/hooks/1M Codex, 0 RAM) or Full (+ Local Hybrid RAG MCP). Default: lite
  --targets list               Comma-separated: all | antigravity,codex,claude. Default: all
  --gpu                        Install NVIDIA CUDA extra (onnxruntime-gpu) for Full profile on Linux
  --no-codex-config            Skip Codex config.toml and named roles
  --dry-run                    Show planned actions without writing files
  -h, --help                   Show this help message
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --profile) PROFILE="${2:?missing value}"; shift 2 ;;
    --targets) TARGETS="${2:?missing value}"; shift 2 ;;
    --gpu) USE_GPU="1"; shift ;;
    --no-codex-config) SKIP_CODEX_CONFIG="1"; shift ;;
    --dry-run) DRY_RUN="1"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if [ "$PROFILE" != "lite" ] && [ "$PROFILE" != "full" ]; then
  echo "ERROR: --profile must be 'lite' or 'full'" >&2
  exit 1
fi

PYTHON_BIN="$(command -v python3 || command -v python || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "ERROR: Python 3.10+ is required for config merging and hooks." >&2
  exit 1
fi

has_target() {
  [ "$TARGETS" = "all" ] || echo ",$TARGETS," | grep -q ",$1,"
}

run_cmd() {
  if [ "$DRY_RUN" = "1" ]; then
    echo "  [dry-run] $*"
  else
    "$@"
  fi
}

echo "=== Universal Agent OS Installer ($(uname -s)) ==="
echo "  Repo:    $REPO_DIR"
echo "  Profile: $PROFILE | Targets: $TARGETS | Dry-run: $DRY_RUN"

run_cmd mkdir -p "$AGENT_OS_ROOT/custom-skills" "$AGENT_OS_ROOT/project-memory" "$AGENT_OS_ROOT/memory/global"
CANON_LINK="$AGENT_OS_ROOT/universal-agent-os"
if [ "$REPO_DIR" != "$CANON_LINK" ] && [ ! -e "$CANON_LINK" ]; then
  run_cmd ln -sfn "$REPO_DIR" "$CANON_LINK"
fi

DRY_FLAGS=()
MERGE_FLAGS=()
if [ "$DRY_RUN" = "1" ]; then
  DRY_FLAGS+=(--dry-run)
  MERGE_FLAGS+=(--dry-run)
fi
if [ "$PROFILE" = "full" ]; then
  MERGE_FLAGS+=(--with-rag)
fi

# 1. Google Antigravity
if has_target "antigravity"; then
  echo ""
  echo "--- Configuring Google Antigravity ---"
  AGY_PLUGIN="$HOME/.gemini/config/plugins/universal-agent-os"
  run_cmd mkdir -p "$AGY_PLUGIN/rules" "$AGY_PLUGIN/hooks"
  run_cmd ln -sfn "$REPO_DIR/adapters/antigravity/plugin.json" "$AGY_PLUGIN/plugin.json"
  run_cmd ln -sfn "$REPO_DIR/adapters/antigravity/rules/AGENTS.md" "$AGY_PLUGIN/rules/AGENTS.md"
  run_cmd ln -sfn "$REPO_DIR/skills" "$AGY_PLUGIN/skills"
  run_cmd ln -sfn "$REPO_DIR/hooks/hooks.json" "$AGY_PLUGIN/hooks.json"
  run_cmd ln -sfn "$REPO_DIR/hooks/safety_guard.py" "$AGY_PLUGIN/hooks/safety_guard.py"

  "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" agy-skills \
    --path "$HOME/.gemini/config/skills.json" \
    --skill-path "$AGENT_OS_ROOT/custom-skills" \
    ${DRY_FLAGS[@]+"${DRY_FLAGS[@]}"}
  "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" agy-mcp \
    --path "$HOME/.gemini/antigravity/mcp_config.json" \
    ${MERGE_FLAGS[@]+"${MERGE_FLAGS[@]}"}
fi

# 2. OpenAI Codex
if has_target "codex"; then
  echo ""
  echo "--- Configuring OpenAI Codex ---"
  run_cmd mkdir -p "$HOME/.codex/skills" "$HOME/.agents/skills"
  if [ -f "$HOME/.codex/AGENTS.md" ] && [ ! -L "$HOME/.codex/AGENTS.md" ] && [ "$DRY_RUN" = "0" ]; then
    cp "$HOME/.codex/AGENTS.md" "$HOME/.codex/AGENTS.md.bak-$(date +%Y%m%d-%H%M%S)"
  fi
  run_cmd ln -sfn "$REPO_DIR/adapters/codex/AGENTS.md" "$HOME/.codex/AGENTS.md"

  for d in "$REPO_DIR/skills"/* "$AGENT_OS_ROOT/custom-skills"/*; do
    [ -d "$d" ] || continue
    sk="$(basename "$d")"
    run_cmd ln -sfn "$d" "$HOME/.agents/skills/$sk"
    run_cmd ln -sfn "$d" "$HOME/.codex/skills/$sk"
  done

  if [ "$SKIP_CODEX_CONFIG" = "0" ]; then
    "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" codex \
      --path "$HOME/.codex/config.toml" \
      ${MERGE_FLAGS[@]+"${MERGE_FLAGS[@]}"}
  fi
fi

# 3. Anthropic Claude Code
if has_target "claude"; then
  echo ""
  echo "--- Configuring Anthropic Claude Code ---"
  run_cmd mkdir -p "$HOME/.claude/skills"
  if [ -f "$HOME/.claude/CLAUDE.md" ] && [ ! -L "$HOME/.claude/CLAUDE.md" ] && [ "$DRY_RUN" = "0" ]; then
    cp "$HOME/.claude/CLAUDE.md" "$HOME/.claude/CLAUDE.md.bak-$(date +%Y%m%d-%H%M%S)"
  fi
  run_cmd ln -sfn "$REPO_DIR/adapters/claude-code/CLAUDE.md" "$HOME/.claude/CLAUDE.md"

  for d in "$REPO_DIR/skills"/* "$AGENT_OS_ROOT/custom-skills"/*; do
    [ -d "$d" ] || continue
    sk="$(basename "$d")"
    run_cmd ln -sfn "$d" "$HOME/.claude/skills/$sk"
  done

  "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" claude-mcp \
    --path "$HOME/.claude.json" \
    ${MERGE_FLAGS[@]+"${MERGE_FLAGS[@]}"}
fi

# 4. Full Profile: Local Hybrid RAG MCP Server
if [ "$PROFILE" = "full" ]; then
  echo ""
  echo "--- Installing Local Hybrid RAG MCP Server ---"
  RAG_DIR="$REPO_DIR/rag-server"
  VENV_DIR="$RAG_DIR/.venv"
  run_cmd mkdir -p "$RAG_DATA_DIR/models"
  if [ ! -f "$RAG_DATA_DIR/projects.json" ] && [ "$DRY_RUN" = "0" ]; then
    cp "$RAG_DIR/projects.example.json" "$RAG_DATA_DIR/projects.json"
    echo "  Created template $RAG_DATA_DIR/projects.json (edit to add your repos)."
  fi

  if [ "$DRY_RUN" = "0" ]; then
    OS_NAME="$(uname -s)"
    PLIST_OUT="$HOME/Library/LaunchAgents/com.universal-agent-os.rag.plist"
    UNIT_OUT="$HOME/.config/systemd/user/universal-agent-rag.service"

    # Stop any running RAG daemon BEFORE indexing so embedded Qdrant never hits exclusive lock
    if [ "$OS_NAME" = "Darwin" ] && [ -f "$PLIST_OUT" ]; then
      launchctl unload "$PLIST_OUT" >/dev/null 2>&1 || true
    elif [ "$OS_NAME" = "Linux" ] && command -v systemctl >/dev/null 2>&1 && systemctl --user show-environment >/dev/null 2>&1; then
      systemctl --user stop universal-agent-rag.service >/dev/null 2>&1 || true
    fi

    if command -v uv >/dev/null 2>&1; then
      if [ "$USE_GPU" = "1" ]; then
        (cd "$RAG_DIR" && uv sync --extra gpu)
      else
        (cd "$RAG_DIR" && uv sync)
      fi
    else
      "$PYTHON_BIN" -m venv "$VENV_DIR"
      "$VENV_DIR/bin/pip" install --upgrade pip
      if [ "$USE_GPU" = "1" ]; then
        "$VENV_DIR/bin/pip" install -e "$RAG_DIR[gpu]"
      else
        "$VENV_DIR/bin/pip" install -e "$RAG_DIR"
      fi
    fi

    echo "  Indexing Universal Agent OS core corpus (downloads ~320 MB ONNX models on first run)..."
    AGENT_OS_ROOT="$AGENT_OS_ROOT" RAG_DATA_DIR="$RAG_DATA_DIR" FASTEMBED_CACHE_PATH="$RAG_DATA_DIR/models" \
      "$VENV_DIR/bin/python" -u "$RAG_DIR/server.py" --index-core

    if [ "$OS_NAME" = "Darwin" ]; then
      "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" render-service \
        --template "$RAG_DIR/services/com.universal-agent-os.rag.plist.template" \
        --output "$PLIST_OUT" \
        --venv-python "$VENV_DIR/bin/python" \
        --rag-server-dir "$RAG_DIR" \
        --agent-os-root "$AGENT_OS_ROOT" \
        --rag-data-dir "$RAG_DATA_DIR" \
        --xml
      launchctl load -w "$PLIST_OUT"
      echo "  macOS LaunchAgent loaded: $PLIST_OUT"
    elif [ "$OS_NAME" = "Linux" ] && command -v systemctl >/dev/null 2>&1 && systemctl --user show-environment >/dev/null 2>&1; then
      "$PYTHON_BIN" "$REPO_DIR/scripts/merge_configs.py" render-service \
        --template "$RAG_DIR/services/universal-agent-rag.service.template" \
        --output "$UNIT_OUT" \
        --venv-python "$VENV_DIR/bin/python" \
        --rag-server-dir "$RAG_DIR" \
        --agent-os-root "$AGENT_OS_ROOT" \
        --rag-data-dir "$RAG_DATA_DIR"
      systemctl --user daemon-reload
      systemctl --user enable --now universal-agent-rag.service
      echo "  Linux systemd user service started: $UNIT_OUT"
    else
      echo "  NOTE: Start RAG daemon manually with: \"$VENV_DIR/bin/python\" \"$RAG_DIR/server.py\" --serve"
    fi
  else
    echo "  [dry-run] would stop existing RAG daemon, install rag-server venv, run --index-core, and start OS background service"
  fi
fi

echo ""
echo "=== Running Doctor Check ==="
"$PYTHON_BIN" "$REPO_DIR/scripts/doctor.py"
echo ""
echo "Install complete! Restart Antigravity / Codex / Claude Code to pick up all changes."
