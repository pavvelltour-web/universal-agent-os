"""Unit tests for the cross-platform PreToolUse safety guard hook."""
from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

HOOK_PATH = Path(__file__).resolve().parents[2] / "hooks" / "safety_guard.py"
SPEC = importlib.util.spec_from_file_location("safety_guard", HOOK_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def test_blocks_destructive_and_prod_commands() -> None:
    hazardous = [
        "rm -rf /",
        "rm -fr /",
        "rm -rf ~",
        "rm -fr ~",
        "rm -rf /home/alice",
        "rm -rf /Users/alice",
        "git reset --hard HEAD~3",
        "git push origin main --force",
        "git clean -fd",
        "git clean -df",
        "git clean -xdf",
        "Remove-Item C:\\ -Recurse -Force",
        "Remove-Item -Recurse -Force C:\\Users\\alice\\.codex",
        "psql -c 'DROP TABLE users;'",
        "vercel --prod",
        "prisma migrate deploy",
        "python send_newsletter.py --broadcast",
    ]
    for cmd in hazardous:
        res = MOD.evaluate_command(cmd)
        assert res["decision"] == "ask", f"Expected guard to ask on: {cmd}"


def test_allows_safe_everyday_commands() -> None:
    safe = [
        "git status --short",
        "git push origin feat/rag-tests",
        "pytest -q",
        "ruff check .",
        "rm -rf ./dist",
        "Remove-Item ./dist -Recurse -Force",
        "vercel dev",
        "prisma generate",
    ]
    for cmd in safe:
        res = MOD.evaluate_command(cmd)
        assert res["decision"] == "allow", f"Unexpected prompt on safe command: {cmd}"


def test_main_handles_non_dict_json_stdin_gracefully(monkeypatch, capsys) -> None:
    for raw in ("[]", '"hello"', "123", '{"toolCall": "bad"}'):
        monkeypatch.setattr(sys, "stdin", io.StringIO(raw))
        MOD.main()
        out = json.loads(capsys.readouterr().out)
        assert out == {"decision": "allow"}
