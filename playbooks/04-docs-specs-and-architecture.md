# Playbook 04. Documentation, Specs, ADRs & Technical Writing

Documentation is executable engineering communication. Stale counts, invented route names, wrong function owners, or bloated filler destroy reviewer trust faster than a code bug.

## 1. The 1:1 Code Fact-Checking Law (Zero Doc Hallucination)

**NEVER write a single route path, migration filename, env var, role name, count, or ownership claim from memory.** Before finalizing ANY doc (`README.md`, `ARCHITECTURE.md`, `CHANGELOG.md`, `infra/README.md`, PRD, or review handoff):

1. **Grep actual routes** directly from controllers (`@Get|@Post|@Put|@Patch|@Delete` / router definitions) and verify exact paths + exact total count.
2. **List actual migration filenames** (`ls schema/migrations/`) and verify exact filenames and order.
3. **Verify security/DB ownership** directly in SQL (`ALTER FUNCTION ... OWNER TO`, `SECURITY DEFINER` vs `SECURITY INVOKER`, `GRANT EXECUTE`) — never lump `guard` and `auth` together if they own different procedures.
4. **Verify env vars & defaults** directly against the config loader (`src/.../config.ts`) and `.env.example` (zero contradictory comments!).
5. **Verify exact commands** — every command in a Quick Start or Verification section must actually exist in `package.json` / `Makefile` / `scripts/` and work as documented.

## 2. Document Archetypes & Exact Templates

### A. Architecture Overview (`docs/ARCHITECTURE.md`)
1. System boundary & runtime processes (API, worker, realtime, static/SPA) from one build.
2. Module dependency map (Mermaid `flowchart LR` + 1-line responsibility per module).
3. Data & security model (schema highlights, migrations list, role separation, RLS, key derivation).
4. Contract & error envelope guarantees.
5. Lifecycle, observability, graceful shutdown, and known non-goals.

### B. Architecture Decision Record (`docs/adr/NNNN-short-title.md`)
- **Status:** Proposed | Accepted | Superseded by NNNN
- **Context:** The concrete engineering problem and constraints (with numbers).
- **Decision:** The chosen approach (1–2 crisp paragraphs).
- **Alternatives Considered:** Option A / B / C with exact pros/cons.
- **Consequences:** What becomes easier, what becomes harder, migration/rollback impact.

### C. Functional Spec / PRD
- **Scope & Explicit Non-Goals:** State clearly what belongs to the current stage vs later stages.
- **Actors, Permissions & Visibility Matrix:** Who can read/write what in every state.
- **State Machine:** Explicit allowed transitions, forbidden transitions, error codes, and TTL/timeout outcomes.
- **Acceptance Criteria:** Testable given/when/then statements (zero ambiguous words like *"fast"* or *"user-friendly"*).

### D. Review / Release Handoff Message
Always structure handoffs to senior reviewers or clients in 5 crisp blocks:
1. **Exact Coordinates:** Repo URL, branch, exact 40-char commit SHA, green CI run URLs.
2. **What Changed / Delivered:** Grouped by module with verified counts and links.
3. **Verification Evidence:** Table of exact checks run (static, unit, live DB/UI, critic verdict).
4. **Invariants Preserved:** Confirm untouched branches (`main`), tags, staging/prod, and frozen files.
5. **Explicit Scope Boundaries:** Clearly state what is intentionally out of scope for this milestone.

## 3. Mermaid Diagram Safety Rules

- Stick strictly to universally supported diagram types: `flowchart TD/LR`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`.
- Always **quote node labels** containing parentheses, colons, brackets, or slashes: `api["API Server (NestJS)"]` instead of `api[API Server (NestJS)]`.
- Never embed raw HTML tags (`<br/>`, `<b>`) inside Mermaid labels when strict renderers are used — keep labels concise and clean.

## 4. Prose & Tone Standard

- **Lead with the conclusion:** Executive summary first, details second — respect the reader's time.
- **Plain, direct language:** No corporate buzzwords, no AI filler (*"In today's fast-paced world..."*, *"It is worth noting that..."*), no hedging when you have verified proof.
- **Clickable links everywhere:** Link every referenced file, PR, CI run, and line range so a reviewer can verify any claim in one click.
