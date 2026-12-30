# 04. Multi-Agent Orchestration, Model Seniority Routing & Adversarial Review

One agent trying to simultaneously explore, architect, code, review itself, and rubber-stamp its own work misses critical bugs and burns context window. Decompose work cleanly across **specialized subagent roles** matched to the right **model seniority tier**.

## 1. Model Seniority Tier Matrix (Antigravity, Codex, Claude Code)

Распределение задач по моделям, стоимость работы субагентов и независимая проверка кода. Use rules/08 §2 for current models and efforts. CLI profiles select a launch configuration. They do not dispatch tasks automatically.

- Match the smallest capable tier to each independent unit. Escalate on uncertainty, failed verification or high stakes. Confirm availability and host permission. An explicit model choice takes precedence. Do not silently downgrade the critic.
- Delegate only if the split pays for its own setup, or if review is required. Give each worker the exact objective, allowed paths, non-goals, input revision, constraints, acceptance checks, output budget and stop condition. No recursive fan-out. Never delegate the same task twice.
- The coordinator owns integration. Recheck evidence and diff against the current revision, rerun affected tests after integration. A reviewer must be independent of the implementation. If unavailable, report the gate as pending.

Choose the **minimum tier that guarantees high correctness**, and escalate immediately to Tier 3 whenever stakes involve architecture, concurrency, security, SQL, or final sign-off:

| Tier | Seniority Role | Antigravity (AGY) | Claude Code | OpenAI Codex | Ideal Tasks |
|---|---|---|---|---|---|
| **Tier 0** | Junior / Utility | `flash_lite` | `haiku` | fast (rules/08) | File discovery, simple grep/AST extraction, repetitive formatting, boilerplate generation from exact spec, log filtering. |
| **Tier 1** | Mid-Level Fast | `flash` | `sonnet` (medium effort) | worker (rules/08) | Targeted codebase surveys, reading 5–15 files to build a map, routine unit tests, drafting docs from verified facts, simple single-file bugfixes. |
| **Tier 2** | Senior Builder (Default) | `inherit` (main workhorse) | `sonnet` (high effort) | builder (rules/08) | Multi-file feature implementation, refactoring, API/UI/dashboard builds, integration tests, standard PR prep. |
| **Tier 3** | Staff Architect & Critic | `pro` / highest reasoning | `opus` | critic (rules/08) | System architecture, SQL/migration/lock-order design, security/crypto/SSRF/RLS audits, **mandatory Adversarial Critic**, hard race/deadlock debugging, final Go/No-Go verdict. |

> **Golden Escalation Rule:** Never run an **Adversarial Critic** on a weaker model than the Implementer. The Critic must always run at **Tier 3** (or equal-to-higher reasoning strength) in a fresh, unbiased read-only context.

## 2. Standard Subagent Roles & Workspace Modes

| Role | Workspace Mode | Tool Scope | Deliverable |
|---|---|---|---|
| **Codebase / Contract Researcher** | `inherit` (read-only) | Read, grep, search | Concise file:line map, invariants list, risks, open questions — zero edits. |
| **Multi-Track Auditor** (2–4 parallel) | `inherit` (read-only) | Read, grep, static checks | Track-isolated findings (Track A: SQL/Concurrency, Track B: Contracts/API, Track C: Security/Crypto/Logic, Track D: Architecture/Rules/Docs). |
| **Implementer** | `inherit` (single) or `share`/`branch` (parallel) | Full write + shell | Clean diff + tests + passing local gates (`exit 0`). |
| **Adversarial Critic** | `inherit` (read-only) | Read, grep, read-only checks | P0/P1/P2 findings with exact `file:line`, exploit/repro path, exact fix, and strict `VERDICT: APPROVE` or `REJECT`. |
| **QA / Runtime Verifier** | `inherit` | Shell / browser / live DB | Live execution evidence (migrations, HTTP smoke, browser UI flows, edge cases, clean `git status`). |

## 3. Parallelization & Context Hygiene Rules

1. **Batch independent work:** Use parallel reads for short lookups. Use separate agents for independent, substantial work when authorized, within runtime capacity. Keep dependent steps ordered.
2. **Isolate parallel writers:** Two subagents must **never** edit the same working tree simultaneously. Either serialize edits through the coordinator or give each parallel writer an isolated workspace (`branch`/`worktree`) and explicitly partition owned files.
3. **Keep parent context clean:** Delegate broad surveys (10+ files) to a Researcher subagent and ask it to return a structured 30–60 line summary with exact `file:line` pointers rather than dumping raw files into the parent thread.
4. **Reuse active subagents for follow-ups:** Message an existing subagent to continue its thread instead of spawning duplicates from scratch.
5. **Reactive waiting (zero polling):** After launching background tasks or subagents, continue independent work or yield cleanly — never burn turns running shell `sleep` or polling loops.
6. **Pass exact identifiers verbatim:** Never summarize or paraphrase user-provided IDs, routes, commit SHAs, file paths, or hard constraints when briefing a subagent.

## 4. Mandatory Adversarial Critic Protocol

Trigger a **Tier-3 Adversarial Critic** before EVERY PR (or whenever touching > 2 logic files, SQL/migrations, auth/RLS/crypto, state machines, concurrency, or public contracts):

### Required 8-Point Audit Checklist
1. **Logic, races & deadlocks:** Concurrency order, lock cycles (`40P01`), stale closures, `AbortController`, double-submit idempotency, clock drift, retry loops.
2. **Lifecycle & leaks:** Unclosed streams/sockets/timers/DB clients, aborted PG transactions (`25P02`), missing `SAVEPOINT` rollbacks, `setState` after unmount.
3. **FP/OOP & quality caps:** Mutations/side-effects inside pure core, `max-lines`, `complexity`, dead code, duplication, missing error causality.
4. **Security & privacy:** Auth-before-422 order, IDOR/UUID oracles, RLS bypasses, SSRF/IPv6/redirect/OOM, crypto malleability, secret leaks, PII in logs.
5. **Contract & schema parity:** Exact match with OpenAPI / DB constraints / SQLSTATE error maps / status codes / headers (`Retry-After`, `X-CSRF-Token`).
6. **Edge cases:** Empty sets, null/3VL SQL traps, antimeridian/timezone boundaries, expired grants/attachments, blocked/hidden actors, concurrent closure.
7. **Test honesty:** Negative & boundary cases covered, zero tests rigged to match buggy code, zero skipped live checks.
8. **Docs & factual parity:** Every claimed route name, count, migration filename, env var, and ownership statement verified against actual code.

### Severity & Resolution Rules
- **P0 (Blocker):** Security hole, data loss/corruption, deadlock, broken build/migration, privilege escalation, silent wrong result. **Must fix.**
- **P1 (High):** Contract violation, privacy/oracle leak, unhandled race/DoS, major spec mismatch, broken boundary. **Must fix.**
- **P2 (Important):** Minor edge-case hardening, doc drift, clarity/hygiene improvement. Fix if small (< 30 min) or track explicitly.
- **Verdict Gate:** Ship **only** after the Critic outputs `VERDICT: APPROVE` with `0 P0` and `0 P1`. If you disagree with a finding, prove it with code + live test — never hand-wave.
