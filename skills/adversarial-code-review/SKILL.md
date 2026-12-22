---
name: adversarial-code-review
description: >-
  Runs an independent, zero-bias adversarial code, SQL, concurrency, security, and contract review
  producing prioritized P0/P1/P2 findings with file:line proof and a hard APPROVE/REJECT verdict.
  Use before opening or merging any non-trivial Pull Request, after multi-file edits, or when
  auditing code written by another agent or developer.
---

# Adversarial Code Review

Use this procedure to execute an uncompromising, evidence-backed review in a fresh read-only context (always on a **Tier 3 senior reasoning model**: AGY `pro`, Claude `opus`, Codex highest reasoning).

## Inputs Required

1. Exact branch/commit diff (`git diff <base>..HEAD` + untracked files via `git status --short`).
2. Active invariants (frozen files, untouched branches/tags, target OpenAPI/DB contracts, security boundaries).

## Mandatory 8-Point Review Procedure

1. **Frozen & Hygiene Gate:** Verify zero edits to frozen schemas/contracts, zero committed agent files (`AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `.cursor/`, `.DS_Store`), zero secrets, zero `eslint-disable`/`@ts-ignore`/`any`/empty `catch {}`.
2. **Concurrency & State Races:** Trace row-lock order across API handlers and background workers (`users -> parent -> child -> tasks`), check `READ COMMITTED` EPQ deadlock vectors (`40P01`), verify idempotency split-TX completion booleans, check frontend `AbortController` / post-unmount leaks.
3. **Security & Privacy:** Verify auth runs before `422`/`404`, no UUID existence oracles or IDOR, `FORCE RLS` & `SECURITY DEFINER` (`SET search_path`, `REVOKE PUBLIC`, exact owner), constant-time canonical HMAC checks (no base64url malleability), outbound SSRF/IPv6/redirect/streaming byte-cap defenses, anti-triangulation for coarsened geo points.
4. **Contract & Error Parity:** Match HTTP statuses, canonical error codes, `Retry-After` / `X-CSRF-Token` headers, strict unknown-field and zero-query-param rejection, and SQLSTATE error mappings (`23514`, `40P01`, `P0001`, `P0002`, `42501`).
5. **FP/OOP & Quantitative Limits:** Confirm pure core has zero side effects/mutations/globals; shell owns deterministic teardown; files `<= 300` lines (`<= 200` UI), functions `<= 40` (`<= 80` tests), cyclomatic `<= 10`, cognitive `<= 12`, params `<= 4`, `knip = 0`, `jscpd` within threshold.
6. **Edge Cases & 3VL Traps:** Check SQL `NOT COALESCE(..., false)`, empty arrays/cursors, antimeridian/timezone clamps, expired grants/attachments, blocked/hidden users, `SAVEPOINT` protection inside active transactions.
7. **Test Integrity:** Verify negative/boundary tests actually test real failure paths and were not rigged to match buggy behavior.
8. **Doc & Claim Fact-Check:** Grep actual routes, migration names, env vars, and SQL function owners against every changed doc.

## Required Output Format

For every real finding (do NOT invent nitpicks to pad the list):
- **`[P0 | P1 | P2]` Short title (`path/to/file:line`)**
- **Concrete repro / exploit path**
- **Exact minimal fix**

End with **exactly one** verdict line:
- `VERDICT: APPROVE` — ONLY if `0 P0` and `0 P1` findings remain.
- `VERDICT: REJECT` — if ANY `P0` or `P1` finding exists.
