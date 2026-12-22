#!/usr/bin/env python3
"""Fast PreToolUse safety guard for Antigravity (cross-platform: Windows, macOS, Linux).

Toggle any guard category below to False whenever you want full autonomy without prompts.
"""
from __future__ import annotations

import json
import re
import sys

# Quick owner toggles (flip to False anytime to relax a guard category)
GUARD_DESTRUCTIVE_GIT_DISK = True
GUARD_PROD_DEPLOY = True
GUARD_LIVE_DB_MIGRATION = True
GUARD_CLIENT_BROADCAST = True

PATTERNS: tuple[tuple[bool, str, str], ...] = (
    # Destructive git / disk / SQL
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\brm\s+-[a-z]*(?:r[a-z]*f|f[a-z]*r)[a-z]*\s+(/|~|/home/[^/\s]+\b|/Users/[^/\s]+\b|\$HOME\b|/mnt/[a-z]\b)",
        "Recursive forced delete of root/home/drive path",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bgit\s+reset\s+--hard\b",
        "Destructive git reset --hard (may discard uncommitted work)",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bgit\s+push\b[^\n]*(\s--force(?:-with-lease)?\b|\s-f\b)",
        "Force git push (rewrites remote history)",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bgit\s+clean\s+-[a-z]*(?:f[a-z]*d|d[a-z]*f)[a-z]*",
        "git clean -fd/-df (deletes untracked files/directories)",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\b(drop\s+database|drop\s+table|truncate\s+table)\b",
        "Destructive SQL DDL/TRUNCATE statement",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bwsl(\.exe)?\s+--unregister\b",
        "WSL --unregister permanently destroys a Linux distribution",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bRemove-Item\b(?=[^\n]*-Recurse\b)[^\n]*([A-Z]:\\(?:[\"'\s]|$)|\\Users\\[^\\]+\\(?:Desktop|\.codex|\.claude|\.gemini)(?:[\"'\s]|$))",
        "Recursive deletion of a protected root or config folder",
    ),
    (
        GUARD_DESTRUCTIVE_GIT_DISK,
        r"(?i)\bFormat-Volume\b|\bdiskpart\b[^\n]*\bclean\b|\bdd\s+if=.*\bof=/dev/",
        "Disk formatting / raw device wipe",
    ),
    # Production deploy guards (flip GUARD_PROD_DEPLOY = False to disable)
    (
        GUARD_PROD_DEPLOY,
        r"(?i)\b(vercel|vc)\b[^\n]*\s(--prod|--production)\b|\b(vercel|vc)\s+promote\b",
        "Production deployment / promotion to Vercel",
    ),
    (
        GUARD_PROD_DEPLOY,
        r"(?i)\b(deploy[-_]?prod|prod[-_]?deploy|release[-_]?prod|fly\s+deploy|kubectl\s+apply\b[^\n]*prod)\b",
        "Production deploy command execution",
    ),
    # Live DB migration guards
    (
        GUARD_LIVE_DB_MIGRATION,
        r"(?i)\bprisma\s+migrate\s+(deploy|reset)\b|\balembic\s+(upgrade|downgrade)\b|\bdrizzle-kit\s+(push|migrate)\b|\bsupabase\s+db\s+(push|reset)\b",
        "Live database schema migration / push / reset",
    ),
    # Client messaging / broadcast guards
    (
        GUARD_CLIENT_BROADCAST,
        r"(?i)\b(broadcast|mass[-_]?send|send[-_]?newsletter|send[-_]?campaign|notify[-_]?all[-_]?clients)\b",
        "Bulk client messaging / broadcast command",
    ),
)


def evaluate_command(cmd: str) -> dict[str, str]:
    """Return {'decision': 'ask', 'reason': ...} on hazard match, else {'decision': 'allow'}."""
    for enabled, pattern, reason in PATTERNS:
        if enabled and re.search(pattern, cmd):
            return {
                "decision": "ask",
                "reason": f"[universal-safety-guard] {reason}. Confirm before executing.",
            }
    return {"decision": "allow"}


def main() -> None:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            print(json.dumps({"decision": "allow"}))
            return
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            print(json.dumps({"decision": "allow"}))
            return
        tool_call = payload.get("toolCall")
        args = tool_call.get("args") if isinstance(tool_call, dict) else None
        cmd = str(args.get("CommandLine") or args.get("command") or "") if isinstance(args, dict) else ""
        print(json.dumps(evaluate_command(cmd)))
    except (json.JSONDecodeError, ValueError, TypeError, OSError):
        print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
