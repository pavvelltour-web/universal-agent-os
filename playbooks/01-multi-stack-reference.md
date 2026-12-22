# Playbook 01. Multi-Stack Engineering Reference

Apply the **Functional Core, Imperative Shell** architecture and strict quality gates idiomatically across every stack.

## 1. TypeScript / Node.js / NestJS / Next.js

- **Strict Compiler & Linter:** `strict: true`, `noUncheckedIndexedAccess: true`, `exactOptionalPropertyTypes: true`, ESLint `--max-warnings=0`, `eslint-plugin-sonarjs`, `knip`, `jscpd`, Prettier.
- **Pure Core:** `src/modules/<domain>-core/` holds `readonly` types, discriminated unions, pure rule engines, mappers, parsers, and error maps (zero NestJS/Express/DB imports; inject `now: Date` or `Temporal.Instant`).
- **Imperative Shell:** NestJS controllers handle HTTP/OpenAPI decorators, auth/CSRF guards, strict body/query limits; services manage DB transactions (`inSession` / `inOptionalSession`); DB adapters encapsulate SQL and pool teardown (`onModuleDestroy`).
- **Next.js / React Server Components:** Keep DB/secrets strictly server-side (`server-only`), avoid client-side request waterfalls (parallel `Promise.all` or server prefetch), validate all Server Action / Route Handler inputs with strict schemas (Zod/Valibot) rejecting unknown keys.
- **Node.js Pitfalls to Always Catch:**
  - `Buffer.from(sig, 'base64url')` ignores trailing padding bits — compare canonical `'utf8'` bytes in `timingSafeEqual`.
  - Unbounded `fetch()` responses can OOM Node — stream with `getReader()` and hard byte cap + `AbortSignal.any([reqSignal, AbortSignal.timeout(ms)])`.
  - `Date` math across DST/timezones is fragile — store/exchange UTC ISO-8601 (`Z`), use `@js-temporal/polyfill` or `Intl.DateTimeFormat` with explicit IANA zones.

## 2. React / React Native / Web Frontend

- **Strict Hooks:** Enforce `react-hooks/exhaustive-deps`, no synchronous `setState` inside `useEffect` for derived data (compute pure selectors instead), no stale refs or post-unmount state updates.
- **Double-Submit Protection:** Every critical mutation button (create, submit, pay, cancel) locks in-flight state and attaches a deterministic `Idempotency-Key`.
- **Cross-Platform Hygiene:** Pure state/reducer/domain core never imports `window`, `document`, `react-native`, or native modules; verify platform boundaries on real web/iOS/Android production bundles.
- **Graceful Degradation:** When maps, geolocation, WebSockets, or optional APIs fail, fall back cleanly to usable list/offline UI with clear human messages — never silently swap in mock fixtures in production.
- **Native Bridges (Kotlin / Swift):** Validate frame counts and UTF-8 byte payloads *before* crossing the JS-to-Native bridge; native views render validated state only and own zero business logic.

## 3. Python (FastAPI, Data Engineering, AI/ML & RAG Pipelines)

- **Tooling Gate:** `ruff check` + `ruff format --check`, `mypy --strict` (or `pyright --strict`), `pytest` with coverage thresholds, `pip-audit` / `uv` lockfile pinning.
- **FP Core + OOP Shell:** Use `@dataclass(frozen=True, slots=True)` or Pydantic v2 `ConfigDict(frozen=True, extra="forbid")` for immutable domain models and strict boundary schemas. Keep FastAPI routers thin; inject DB sessions/HTTP clients (`httpx.AsyncClient`) via `Depends(...)` with `lifespan` context manager cleanup.
- **Concurrency & Async Pitfalls:** Never call blocking sync I/O (`requests`, heavy CPU/embeddings, sync psycopg) directly on the `asyncio` event loop — use async drivers (`asyncpg`, `httpx`) or `asyncio.to_thread` / worker queues. Always set explicit connect/read timeouts and streaming response size caps.
- **Data/ML Discipline:** Deterministic random seeds in tests/evals, schema validation on input dataframes/JSONL, streaming batch ingestion (never load multi-GB corpora into RAM at once).

## 4. PostgreSQL / PostGIS / SQL

- **Forward-Only Migrations:** Numbered `001_...sql`, `002_...sql`, immutable SHA-256 checksums, executed twice from empty DB under a non-superuser role (`NOSUPERUSER NOINHERIT`).
- **Security & RLS:** `FORCE ROW LEVEL SECURITY` on user/tenant tables, `REVOKE ALL FROM PUBLIC` on all functions, `SET search_path = pg_catalog, ...` on every `SECURITY DEFINER`, separate read-only guard owner vs mutating auth owner, zero `app_runtime` access to credential tables.
- **Concurrency & Correctness:**
  - Canonical lock hierarchy across all endpoints and workers; `FOR KEY SHARE` / `FOR NO KEY UPDATE` where sufficient.
  - Cancel pending worker rows via `WHERE id IN (SELECT id FROM tasks WHERE ... FOR NO KEY UPDATE SKIP LOCKED)` to avoid EPQ deadlocks (`40P01`).
  - Guard nullable booleans with `NOT COALESCE(cond, false)` (SQL 3-valued logic!).
  - Index all foreign keys and spatial columns (`GiST` for PostGIS `ST_Covers` / `ST_DWithin` / bbox queries); verify query plans with `EXPLAIN (ANALYZE, BUFFERS)`.
  - Enforce domain constraints in DB (`CHECK`, partial `UNIQUE`, triggers) as last line of defense alongside application rules.

## 5. Go & Rust (Services, CLIs, High-Throughput Workers)

- **Go:** `gofmt`, `golangci-lint` (zero warnings), `go test -race ./...`, `govulncheck`. Pass `context.Context` first everywhere, never leak goroutines (tie to `errgroup`/cancelable context), wrap errors with `%w` (`errors.Is`/`errors.As`), keep interfaces small at the consumer side.
- **Rust:** `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo audit`. Use strong newtypes & enums for domain state, `Result` + `thiserror`/`anyhow` (zero `.unwrap()`/`.expect()` in production paths), explicit timeouts and bounded channels (`tokio::sync::mpsc::channel(cap)`).

## 6. Mobile Native (Kotlin Android & Swift iOS)

- **Kotlin:** `ktlint` / `detekt`, immutable `data class` + `sealed interface` with exhaustive `when`, structured concurrency (`CoroutineScope` bound to lifecycle, zero `GlobalScope`), never log PII or tokens in `Log.*`.
- **Swift:** `swiftlint --strict`, value types (`struct`, `enum` with associated values), Swift Concurrency (`async`/`await`, `@MainActor` isolation, cancellation-aware `Task`), Keychain for secrets (never `UserDefaults`).
