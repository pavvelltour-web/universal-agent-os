#!/usr/bin/env bash
set -euo pipefail

# Cleanly unlinks Universal Agent OS plugin/rules/skills and stops its OS RAG daemon.
# Verifies symlink ownership before unlinking. Preserves project-memory/, custom-skills/, and *.bak-* backups.

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_OS_ROOT="${AGENT_OS_ROOT:-$HOME/agent-os}"
CANON_LINK="$AGENT_OS_ROOT/universal-agent-os"
echo "=== Uninstalling Universal Agent OS links & RAG service ==="

unlink_if_owned() {
  local link="$1"
  if [ -L "$link" ]; then
    local target
    target="$(readlink "$link" || true)"
    case "$target" in
      "$REPO_DIR"*|"$CANON_LINK"*)
        rm -f "$link"
        echo "  Unlinked: $link"
        ;;
    esac
  fi
}

# Stop and remove OS RAG daemon if installed
if [ "$(uname -s)" = "Darwin" ]; then
  PLIST="$HOME/Library/LaunchAgents/com.universal-agent-os.rag.plist"
  if [ -f "$PLIST" ]; then
    launchctl unload "$PLIST" >/dev/null 2>&1 || true
    rm -f "$PLIST"
    echo "  Removed macOS LaunchAgent: $PLIST"
  fi
elif command -v systemctl >/dev/null 2>&1; then
  UNIT="$HOME/.config/systemd/user/universal-agent-rag.service"
  if [ -f "$UNIT" ]; then
    systemctl --user disable --now universal-agent-rag.service >/dev/null 2>&1 || true
    rm -f "$UNIT"
    systemctl --user daemon-reload >/dev/null 2>&1 || true
    echo "  Removed systemd user unit: $UNIT"
  fi
fi

# Remove Antigravity plugin dir
AGY_PLUGIN="$HOME/.gemini/config/plugins/universal-agent-os"
if [ -e "$AGY_PLUGIN" ]; then
  rm -rf "$AGY_PLUGIN"
  echo "  Removed Antigravity plugin: $AGY_PLUGIN"
fi

if command -v python3 >/dev/null 2>&1; then
  python3 "$REPO_DIR/scripts/merge_configs.py" remove-roles --path "$HOME/.codex/config.toml"
else
  echo "Python 3 unavailable. Keeping Codex role files."
fi

# Remove symlinked routers ONLY if owned by Universal Agent OS
unlink_if_owned "$HOME/.codex/AGENTS.md"
unlink_if_owned "$HOME/.claude/CLAUDE.md"

# Remove owned symlinks for the 10 bundled skills
for d in "$REPO_DIR/skills"/*; do
  [ -d "$d" ] || continue
  sk="$(basename "$d")"
  unlink_if_owned "$HOME/.agents/skills/$sk"
  unlink_if_owned "$HOME/.codex/skills/$sk"
  unlink_if_owned "$HOME/.claude/skills/$sk"
done

echo "Done. Your ~/agent-os/project-memory, ~/agent-os/custom-skills, and *.bak-* backups were preserved."
