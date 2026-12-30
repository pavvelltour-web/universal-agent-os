# 01. Functional Core, Imperative Shell & Clean Code Discipline

Write code that is short, composable, predictable, and hard to misuse. Combine **Functional Programming (FP)** for domain logic with **Object-Oriented Programming (OOP)** strictly where stateful lifecycle and resource ownership belong.

## 1. Functional Core (Pure Domain Logic)

All business rules, state transitions, reducers, eligibility calculators, validators, parsers, mappers, classifiers, and error mappers live in a **Pure Functional Core**:

- **Zero side effects:** No DB queries, HTTP calls, filesystem reads, environment lookups (`process.env`), `console.*`, `Date.now()`, `new Date()`, or `Math.random()` inside pure modules. Inject `now` / `clock: () => Date` and deterministic seeds/keys explicitly.
- **Immutability by default:** Prefer `const`, `readonly`, `Readonly<T>`, `ReadonlyArray<T>`, `ReadonlyMap`, `ReadonlySet`. Avoid `let` reassignments and in-place `.push()` / `.splice()` / `.sort()` mutations; use `map`, `filter`, `flatMap`, `reduce`, `toSorted`, and object spread.
- **Make illegal states unrepresentable:** Model workflows and outcomes with **discriminated unions** (`{ ok: true; value: T } | { ok: false; errors: readonly FieldError[] }`, state machines) and enforce **exhaustive `switch`** checks (no catch-all `default` that silently hides newly added variants).
- **Parse, don't validate:** Convert raw `unknown` external inputs into narrow, branded/validated domain types at the boundary; downstream core functions never re-check `typeof x === 'string'`.

## 2. Imperative / OOP Shell (Thin Resource & I/O Layer)

Use classes and imperative orchestration **only** at the outer shell (controllers, repositories, DB pools, HTTP/gRPC adapters, native platform bridges, WebSocket/stream managers, workers):

- **Single ownership & deterministic teardown:** Every class holding timers, sockets, streams, subscriptions, `AbortController`, or DB clients must own a deterministic `dispose()` / `close()` / `onModuleDestroy()` lifecycle. Zero leaked timers or late callbacks after teardown.
- **No hidden business rules in shells:** Controllers parse HTTP/auth/CSRF/idempotency, call services, and serialize DTOs. Native UI views and SQL adapters never duplicate domain eligibility formulas.
- **Constructor dependency injection:** Inject typed config, DB pool, clock, external adapters, and loggers through constructors — never read globals or `process.env` deep inside services.

## 3. Hard Quantitative Quality Limits

Ограничения на размер функции и длину файла, сложность и дублирование проверяй по таблице и правилам репозитория. Сначала найди реализацию, которую можно переиспользовать.

**Before delivery:** Turn each business invariant into an observable outcome. For a bug, reproduce it first and run the regression before and after. Test happy path, invalid input and exact boundaries. For mutable data include retries, partial failure and concurrent operations as applicable. Use an independent expected result. Format only touched code with the project formatter. Review the diff for duplicated business rules and dead paths. Run all required commands from the project and CI, including the full gate in rules/07. Never substitute a passing lint check for behavior or mark unavailable checks green.

Enforce these thresholds via linters/CI (adjust slightly only when a language's idiomatic tooling has an established equivalent):

| Metric | Target Limit | Why It Matters |
|---|---|---|
| File length (non-blank/non-comment) | `<= 300` lines (`<= 200` for UI components) | Forces clean modular boundaries; keeps files legible to both humans and LLM context windows. |
| Function / method length | `<= 40` lines (`<= 80` in tests) | Prevents god-functions and hidden state coupling. |
| Cyclomatic complexity | `<= 10` | Guarantees every branch can be reasoned about and unit-tested. |
| Cognitive complexity | `<= 12` | Eliminates nested boolean spaghetti. |
| Nesting depth (`max-depth`) | `<= 3` | Use guard clauses and early returns instead of deep pyramids. |
| Function parameters (`max-params`) | `<= 4` | Pass a single typed `Readonly<{ ... }>` options object when a function needs > 3–4 inputs. |
| Dead code (`knip` / equivalent) | `0` unused files, exports, types, or deps | Prevents rot, confusion, and accidental dead-path edits. |
| Copy-paste duplication (`jscpd`) | `<= 1.2%–1.5%` | Extract small pure helpers instead of cloning logic across endpoints/components. |
| Compiler warnings / linter warnings | `0` (`--max-warnings=0`) | Warnings ignored today become silent bugs tomorrow. |

## 4. Strict Typing & Error Hygiene

- **Strictest compiler mode:** In TypeScript enable `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`. In Python use `mypy --strict` / `pyright strict`. In Rust/Go treat compiler & `clippy`/`golangci-lint` warnings as errors.
- **Zero escape hatches:** Never use `any`, unsafe `as unknown as X` casts on untrusted inputs, `@ts-ignore`, `@ts-expect-error`, or `eslint-disable` to silence real issues.
- **Preserve error causality:** Never swallow errors with empty `catch {}`. Either handle a specific expected error code explicitly (e.g., PostgreSQL `P0002` inside a savepoint) or rethrow / wrap with `{ cause: error }` and emit a sanitized structured log entry.

## 5. Formatting, Vertical Rhythm & Readability

- **Standard horizontal indents:** 2 spaces (TS/JS/TSX/JSON/YAML/CSS via Prettier), 4 spaces (Python via Ruff, Kotlin via ktlint, Swift via SwiftLint), tabs (`gofmt` for Go), standard `rustfmt` for Rust. Always `LF` line endings, UTF-8.
- **Vertical rhythm (no walls of text):**
  - Blank line after import blocks.
  - Blank lines around function declarations, exported blocks, multiline constants, and class methods.
  - Blank lines between logical phases inside tests (`arrange` / `act` / `assert`) and between `test(...)` blocks.
- **Meaningful names, zero comment noise:** Name functions by domain intent (`resolveEligibleChargeSource`, not `handleData2`). Comments explain **why** (invariants, concurrency order, external quirks), never restate **what** obvious code does.

## 6. Modular Splitting Without Over-Fragmentation

Split a file when it crosses ~250–300 lines OR mixes distinct responsibilities:
- `*.sql.ts` / `*.queries.ts` (SQL text + typed query runners),
- `*-mapper.ts` / `*-rules.ts` (pure FP transformations & domain rules),
- `*.service.ts` (thin imperative transaction orchestration),
- `*.controller.ts` (HTTP boundary & OpenAPI decorators).

Do **not** create 10-line micro-files that scatter a single coherent concept across 8 folders. Aim for high cohesion, low coupling, and short, obvious files.
