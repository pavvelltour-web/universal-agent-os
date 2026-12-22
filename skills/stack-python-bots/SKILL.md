---
name: stack-python-bots
description: >-
  Focused engineering checklist for Python 3.12+ services, Telegram bots,
  FastAPI backends, and SQLite/Postgres data pipelines. Load when debugging,
  refactoring, or extending Python code.
---

# Stack Playbook: Python Services, Telegram Bots & SQLite/Postgres

## Runtime & Tooling
- Prefer `uv` for fast virtual environments and dependency resolution, and `ruff check` / `ruff format --check` for instant linting.
- Preserve each project's existing `.venv` and pinned Python version rather than recreating environments unnecessarily.
- Never hardcode bot tokens, API keys, or chat IDs; always read from `.env` and validate missing variables cleanly at startup.

## Database & Data Safety (SQLite / Postgres / Excel)
- **Before modifying a live SQLite database or running a migration/import**, copy a timestamped backup (`database.db.bak-YYYYMMDD-HHMMSS`).
- Use parameterized SQL queries (`?` / `%s`), explicit transactions (`with conn:`), and WAL mode (`PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000;`) for concurrent SQLite services.
- Normalize dates, timezones, and Unicode strings explicitly (especially when ingesting `.xlsx` or `.csv` files).

## Telegram Bot Reliability
- Guard handler exceptions with structured logging so one malformed update never crashes polling/webhook loops.
- Make scheduled reminders and notifications idempotent (record sent state by date/event ID so restarts never double-send).

## Verification Gate
1. `ruff check <touched_files>` (or `python -m py_compile <files>` if `ruff` is unavailable).
2. Run targeted `pytest` tests or an isolated dry-run against a copied test DB (never mutate production data during verification).
