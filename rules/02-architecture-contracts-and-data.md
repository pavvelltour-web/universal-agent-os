# 02. System Architecture, Contracts, Concurrency & Data Integrity

Good architecture makes entire classes of bugs impossible by construction — at the boundary, in the database, and across services.

## 1. Layered Architecture & Dependency Direction

Enforce unidirectional dependencies:

```text
[ Transport / UI / CLI / Worker ]  -->  [ Application Services / Use Cases ]  -->  [ Pure Domain Core ]
                                                      |
                                                      v
                                          [ Ports / Interfaces ]  <--  [ DB / HTTP / Native Adapters ]
```

- **Domain Core** imports zero frameworks, zero transport libraries, zero DB drivers, zero DOM/native SDKs.
- **Platform/Module Boundaries:** Cross-platform code (shared core) must never import web-only (`window`, `document`) or mobile-only native modules. Verify boundaries automatically on real production bundles.
- **Explicit Projections:** Public read endpoints and UI cards must always map explicit allowlisted fields — never serialize raw ORM entities, DB `SELECT *` rows, or internal columns directly to HTTP responses.

## 2. Single Source of Truth for Contracts

- **API-First / Schema-First:** OpenAPI, JSON Schema, Protobuf, and DB schemas are contractual artifacts, not afterthoughts.
- **Exact Wire Parity:** Request validation, query parameters, status codes (`400` vs `401` vs `403` vs `404` vs `409` vs `413` vs `415` vs `422` vs `429` vs `503`), error codes, headers (`Retry-After`, `X-Request-Id`, `X-CSRF-Token`, `Cache-Control`), and pagination cursors must match the contract byte-for-byte.
- **Strict Boundary Parsing:**
  - Reject unknown fields in JSON request bodies (fail closed with `422`).
  - Reject unknown query parameters — including on zero-query `GET` endpoints!
  - Always validate authentication **before** returning field-level `422` or existence-revealing `404`/`409` (no unauthenticated UUID oracles).
- **Canonical Error Envelope:** Every HTTP failure returns one uniform machine-readable JSON shape (`{ error: { code, message, request_id, details? } }`) with `Cache-Control: no-store` and `X-Content-Type-Options: nosniff`. Never leak stack traces, SQL errors, table names, or raw upstream SDK errors.

## 3. Idempotency & Multi-Transaction Safety

- **Single-TX Mutations:** Whenever an operation only touches the database, claim the `Idempotency-Key`, execute the domain mutation, and complete the idempotency record inside **one atomic DB transaction** so any failure rolls back the claim cleanly.
- **External-I/O Mutations (Split-TX Pattern):** Never hold a DB transaction or row lock open during external HTTP/SMTP/payment calls!
  1. **TX 1:** Validate preconditions + claim idempotency key (`in_progress` / `102`) + commit.
  2. **External Call:** Execute outbound HTTP/SMTP with strict timeout, size cap, and client-disconnect `AbortSignal`.
  3. **TX 2:** Verify and complete idempotency record — **check the boolean completion return value!** If the claim was lost/expired (`false`), throw `409 IDEMPOTENCY_IN_PROGRESS` and **do not** blindly release/delete a concurrent retry's fresh claim.
  4. **Failure Compensation:** On transient failure *while still holding the claim*, release the claim in a compensating TX (and log sanitized stderr on release error).
- **Key Hashing:** Canonicalize JSON keys deterministically before SHA-256 hashing so key reordering replays cleanly while payload mutations reliably return `409 IDEMPOTENCY_KEY_REUSED`.

## 4. Database, Migrations & Concurrency Mastery

- **Forward-Only Immutable Migrations:** Never edit an already-applied/shipped migration. Record SHA-256 checksums in a migrations table, fail closed on checksum drift, and test applying all migrations **twice** from an empty database under a **non-superuser** migration role.
- **Canonical Lock Ordering (Zero Deadlocks):**
  - Define and document one global row-lock hierarchy across ALL endpoints and background workers (e.g., `users -> parent_entity -> child_launches -> child_responses -> scheduled_tasks`).
  - Use the weakest safe lock (`FOR KEY SHARE` when only preventing parent deletion/key changes, `FOR NO KEY UPDATE` when updating non-key columns, `FOR UPDATE` only when strictly required).
  - Sample `v_now := clock_timestamp()` **after** acquiring blocking locks so cooldown/TTL comparisons reflect post-wait reality.
  - When API transactions cancel pending worker queue rows while workers claim rows in the reverse order (`tasks -> parent`), cancel queue rows with `WHERE id IN (SELECT id FROM tasks WHERE ... AND state = 'pending' FOR NO KEY UPDATE SKIP LOCKED)` to eliminate `READ COMMITTED` EPQ AB-BA deadlocks (`40P01`).
  - Perform secondary inserts (notifications, audit logs) **after** primary locking and refund loops.
- **Savepoints Inside Transactions:** When a non-fatal lookup inside an active transaction can raise a domain `NOT FOUND` (`P0002`) under concurrent state change, wrap it in `SAVEPOINT ... / RELEASE / ROLLBACK TO SAVEPOINT` so the outer transaction never enters aborted state (`25P02`).
- **Least-Privilege Roles & RLS:**
  - Separate DB login roles by blast radius: `api_runtime`, `auth_gateway`, `worker`, `realtime`, `migrator`, `backup` — zero `SUPERUSER` in runtime or migrations.
  - Enable `FORCE ROW LEVEL SECURITY` on tenant/user tables.
  - Every `SECURITY DEFINER` function must set an explicit `SET search_path = pg_catalog, ...`, `REVOKE ALL FROM PUBLIC`, grant `EXECUTE` only to exact caller roles, and separate read-only guard ownership from mutating auth ownership.
  - Guard against SQL 3-valued logic (`NOT COALESCE(expr, false)` instead of `NOT expr` on nullable expressions).
- **Keyset Pagination & Bounded Queries:** Prefer keyset `(timestamp, id)` pagination with HMAC-signed scoped cursors over `OFFSET`. Enforce hard `LIMIT` ceilings and `statement_timeout` on all user-facing queries.

## 5. Background Workers & Real-Time Channels

- **Lease-Based Execution:** Claim tasks via `FOR UPDATE SKIP LOCKED` with explicit lease expiry. Commit `attempts` increment in TX 1 before executing fallible work so poison pills dead-letter deterministically instead of looping forever.
- **Idempotent Re-execution:** Every worker handler must verify current entity state under lock and safely no-op if already transitioned; deferring a task must not consume retry attempts.
- **Graceful Shutdown:** Handle `SIGINT` / `SIGTERM` cleanly — stop accepting new work, drain in-flight requests/tasks within timeout, close pools and WebSockets cleanly.
