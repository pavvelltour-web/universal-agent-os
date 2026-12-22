#!/usr/bin/env bash
set -euo pipefail

# Safely adds local agent files to a repository's .git/info/exclude (machine-local only,
# never modifies tracked .gitignore and never stages agent files into product Git history).
if [ "$#" -lt 1 ]; then
  echo "Usage: $0 /path/to/git-repo [/path/to/another-repo ...]" >&2
  exit 1
fi

PATTERNS=(
  "AGENTS.md"
  "CLAUDE.md"
  "GEMINI.md"
  ".agents/"
  ".agent/"
  ".claude/"
  ".cursor/"
  "rules/"
  "graphify-out/"
  ".DS_Store"
)

for repo in "$@"; do
  exclude_file="$repo/.git/info/exclude"
  if [ ! -f "$exclude_file" ]; then
    echo "ERROR: Not a git repository root (missing $exclude_file): $repo" >&2
    exit 1
  fi

  added=0
  for pattern in "${PATTERNS[@]}"; do
    if ! grep -Fqx "$pattern" "$exclude_file"; then
      printf '%s\n' "$pattern" >> "$exclude_file"
      added=$((added + 1))
    fi
  done
  echo "OK: $repo (.git/info/exclude updated, added=$added patterns)"
done
