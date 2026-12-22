---
name: safe-review-and-release
description: >-
  Independent diff audit and release readiness checklist covering security,
  tenant isolation, data integrity, regressions, and rollback safety. Load when
  reviewing a PR, branch, or production hotfix.
---

# Independent Review & Release Checklist

## 1. Scope & Diff Hygiene
- Inspect `git status --short` and `git diff --stat`.
- Flag any unintended file edits, debug leftovers, hardcoded localhost URLs, or committed secrets (`.env`, tokens, private keys).

## 2. Correctness & Edge Cases
- Verify null/empty states, timezone/locale handling, error propagation, and idempotency on retries.
- Check concurrency/race conditions on counters, balances, unique inserts, webhooks, and scheduled jobs.

## 3. Security & Boundaries
- AuthN/AuthZ enforced server-side on every mutated or private read route.
- Tenant/workspace isolation verified in SQL/ORM queries (no IDOR).
- Untrusted inputs validated; no raw SQL interpolation, unsafe `dangerouslySetInnerHTML`, SSRF, or path traversal.

## 4. Verification Proof
- Confirm concrete commands actually ran on the final revision (`typecheck`, `lint`, `tests`, `build`, or live smoke test).
- Report findings ordered by severity (`P0 blocker` → `P1 bug/risk` → `P2 cleanup`) with exact `file:line` references.
