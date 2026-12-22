#!/usr/bin/env bash
set -euo pipefail

# Non-destructive project bootstrap (Bash 3.2+ compatible for macOS, Linux, WSL):
#   1. Adds agent patterns to .git/info/exclude (0 tracked git diff)
#   2. Scaffolds 6 structured Project History Topics in ~/agent-os/project-memory/<slug>/topics/
#   3. Builds free deterministic AST Graphify graph if `graphify` CLI is installed

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 /path/to/git-repo [project-slug]" >&2
  exit 1
fi

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_REPO="$(cd "$1" && pwd)"
SLUG="${2:-$(basename "$TARGET_REPO" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9_-' '-' | sed 's/^-//;s/-$//')}"
TOPICS_DIR="${AGENT_OS_ROOT:-$HOME/agent-os}/project-memory/$SLUG/topics"

if [ -d "$TARGET_REPO/.git" ]; then
  bash "$REPO_DIR/scripts/install-local-exclude.sh" "$TARGET_REPO"
fi

mkdir -p "$TOPICS_DIR"

write_if_missing() {
  local target="$1"
  if [ ! -f "$target" ]; then
    cat > "$target"
  fi
}

write_if_missing "$TOPICS_DIR/00-INDEX.md" <<EOF
# $SLUG — Project History Topics Index

- [01-architecture-and-invariants.md](./01-architecture-and-invariants.md)
- [02-decisions-log.md](./02-decisions-log.md)
- [03-bugs-and-postmortems.md](./03-bugs-and-postmortems.md)
- [04-verification-and-ci-log.md](./04-verification-and-ci-log.md)
- [05-open-questions-and-handoffs.md](./05-open-questions-and-handoffs.md)
EOF

write_if_missing "$TOPICS_DIR/01-architecture-and-invariants.md" <<EOF
# $SLUG — Architecture & Non-Negotiable Invariants

- Repo path: \`$TARGET_REPO\`
- Frozen contracts & boundaries: _(document here)_
EOF

write_if_missing "$TOPICS_DIR/02-decisions-log.md" <<EOF
# $SLUG — Architecture & Product Decisions Log (ADRs)

EOF

write_if_missing "$TOPICS_DIR/03-bugs-and-postmortems.md" <<EOF
# $SLUG — Bugs, Root Causes & Postmortems

EOF

write_if_missing "$TOPICS_DIR/04-verification-and-ci-log.md" <<EOF
# $SLUG — Verification, Test & CI Proof Log

EOF

write_if_missing "$TOPICS_DIR/05-open-questions-and-handoffs.md" <<EOF
# $SLUG — Open Questions & Session Handoffs

EOF

echo "OK: Project History Topics ready at $TOPICS_DIR"

if command -v graphify >/dev/null 2>&1 && [ ! -f "$TARGET_REPO/graphify-out/graph.json" ]; then
  echo "Building deterministic AST graph (0 LLM tokens)..."
  (cd "$TARGET_REPO" && graphify update . >/dev/null 2>&1 || true)
fi
