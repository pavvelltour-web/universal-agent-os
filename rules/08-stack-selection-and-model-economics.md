# 08. Objective Stack Selection, Model Unit-Economics & Personal Harness

Build the **right** system with the **objectively best stack for the constraints** and a **high-rigor, cost-aware model tiering harness** that prevents regressions, token waste, and unsolicited refactoring.

---

## 1. Objective, First-Principles Stack Selection (No Default-Language Bias)

Как выбрать стек для проекта. Уточни цель, нагрузку, допустимые задержки, бюджет, ограничения по памяти, инфраструктуре и поддержке. Не переспрашивай то, что уже есть в задании или репозитории.

1. Inspect existing dependencies, interfaces and deployment constraints first. For an established codebase, prefer a compatible solution unless measured constraints warrant change.
2. Before a major design, group unresolved questions that materially change the plan. Explain why they matter. Wait for blocking decisions while continuing independent work. State reversible assumptions for minor gaps.
3. For a real stack decision compare at least two viable options against the same constraints, including ongoing costs and migration risk. Give a recommendation, tradeoff and the condition that would change it. Verify uncertain performance claims with a representative test. Treat examples below as candidates.

Never default lazily to JavaScript/Node (or restrict artificially to any 1–2 languages). Evaluate the **actual technical and business constraints** first (latency, concurrency, hardware/IoT drivers, memory/CPU footprint, ecosystem libraries, type safety, team maintainability, deployment target) and briefly explain **why** the chosen stack wins over alternatives:

- **High-concurrency I/O, IoT/hardware telemetry, edge/embedded, strict latency or memory budgets:** evaluate **Go**, **Rust**, **C++**, **Elixir/BEAM**, or **C#/.NET** alongside Node/Python based on exact hardware SDKs, protocol support (MQTT, Modbus, gRPC, WebSockets), and operational simplicity.
- **AI/LLM orchestration, RAG/ML, data/Excel pipelines, automation & Telegram bots:** **Python 3.12+** (FastAPI + Pydantic v2 `frozen=True, extra="forbid"` + `uv` + `ruff`) is usually strongest; switch when hard latency/runtime constraints dictate otherwise.
- **Web apps, B2B SaaS, CRMs, Mini-ERPs & API backends:** **TypeScript** (Next.js / React + NestJS or FastAPI / Go / Java / .NET backend) based on domain complexity, shared contracts, and deployment target.
- **Mobile apps:** **Flutter**, **React Native**, or **native Kotlin/Swift** depending on UI fidelity, hardware/BLE/camera needs, and shared codebase value.
- **Data stores:** **PostgreSQL** (+ PostGIS / TimescaleDB where justified) as default ACID store; **SQLite WAL** for compact single-node services/bots; **Qdrant** / `pgvector` for Hybrid RAG. Introduce extra stores/brokers only with clear measured need (ADR).

---

## 2. Self-Updating Model Unit-Economics & Seniority Harness (High-Rigor Efforts)

Route by **capability tier + elevated thinking effort**, never hardcoding stale model IDs across playbooks. Resolve live models from each harness registry (`antigravity.google/docs/models.md` / `invoke_subagent` enum, `~/.codex/models_cache.json`, Claude Code aliases):

| Tier | Economics Role | Antigravity (Live 2026+) | OpenAI Codex (Profiles) | Claude Code | Mandatory Use Cases |
|---|---|---|---|---|---|
| **Tier 0** | Fast Utility | `Gemini Helium (Low–Medium)` / `flash_lite` | `--profile fast` (`gpt-6-luna`, `medium`) | `haiku` | File discovery, grep/log triage, boilerplate from exact spec, CI babysitter checks. |
| **Tier 1** | High-ROI Workhorse & Subagents | `Gemini Helium (Medium–High)` / `flash` | `--profile worker` (`gpt-6.1-terra`, `high`) | `sonnet` (medium) | Subagent workers, read-only module surveys, routine unit tests, doc drafts, parallel `/swarm` executors. |
| **Tier 2** | Senior Builder (implementation) | `Gemini Neon (High)` / `Orchestrator (Neon)` | `--profile builder` (`gpt-6.2-sol`, `high`) | `sonnet` (high) | Everyday multi-file features, backend/DB/API flows, mini-ERP dashboards, integration tests. |
| **Tier 3** | Staff Architect & Mandatory Critic | **`Gemini Neon (XHigh)`** / `Gemini Carbon (High)` / `pro` | `--profile critic` (`gpt-6.3-astra`, `xhigh` / `codex-auto-review`) | `opus` (high/max) | Hard architecture, SQL/RLS/concurrency/security audits, **mandatory independent Adversarial Critic on all major modules/PRs**, complex root-cause debugging. |

> **Model changes:** Verify the live catalog. Keep this table, ~/.codex/config.toml profiles, ~/.codex/agents/uaos_*.toml and adapters/codex/AGENTS.md aligned on Windows and WSL. Match both model and reasoning effort. Watch follows fast. Preserve explicit main model choices. Check active routers and role discovery with codex debug prompt-input before claiming success.

---

## 3. Token-Efficiency & Personal Operating Discipline

1. **Zero Unsolicited Refactoring:** Never rewrite working code outside the explicit task scope. Unrequested refactors waste tokens and introduce hidden regressions.
2. **Simplify Features (KISS) When Cleaner:** Proposing a simpler design that hits the business goal with less complexity is encouraged — while preserving security, contracts, and data integrity.
3. **Zero Skill Spam & Zero Skill Ignorance:**
   - Never dump all skills at once; load **only** matching `SKILL.md` on demand.
   - Use **`graphify`** (`query`/`path`/`explain`) + **Hybrid RAG (`universal-agent-rag`)** + **`rg`/`sg`** BEFORE broad raw file reads.
   - Activate **`dashboard-architect`** (or your custom UI workbench skill) specifically for mini-ERP systems, structured operational dashboards, and multi-module admin interfaces.
4. **Clarify Deeply First, Then Execute Fast:**
   - Before major or ambiguous tasks, resolve material unknowns together per §1; once clear, execute end-to-end.
5. **Decision-First Summary Format:**
   - Chosen solution & **WHY**, alternatives considered & impact, `[CRITICAL]` / `[HIGH]` risks explicitly highlighted, and real verification proof (build, tests, mobile + desktop checks — zero fake "all done").
6. **Configurable Safety Gates (`safety_guard.py`):**
   - Ask confirmation before destructive Git/disk/SQL operations, live DB migrations, client broadcasts, and prod deploys (each guard category is a top-level boolean toggle in `safety_guard.py` so the owner can relax deploy gates anytime).

---

## 4. Conflict Precedence & Automatic Project Self-Setup

### A. Strict Precedence When Project Rules Contradict Global Rules
Never let an outdated project file silently weaken quality, security, or review rigor, and never let a generic rule break project-specific business contracts:

| Dimension | Who Wins | Concrete Rule |
|---|---|---|
| **Security, Secrets, Zero Weakened Gates & Safety** | **Global `universal-agent-os`** | Never weakened by any project doc (`gitleaks`/`semgrep`/`audit`, no `eslint-disable`/`@ts-ignore`/`any`/`--no-verify`). |
| **Mandatory Tier-3 Adversarial Critic & Proof** | **Global `universal-agent-os`** | Always run independent Tier-3 Critic (`Neon XHigh` / `gpt-6.3-astra xhigh` / `Opus`) on major changes/PRs even if project `AGENTS.md` omits it. |
| **Live Model Tiers (`Tier 0..3`)** | **Global `rules/08`** | Outdated model names inside old project docs (`GPT-5.x`, `GPT-6.1 Sol`, etc.) are historical artifacts — map roles to live Tier 0..3 (`Luna` / `Terra` / `Sol 6.2` / `Astra 6.3` or `Helium` / `Neon` / `Neon XHigh`). |
| **Zero Unsolicited Refactoring & Response Style** | **Global `rules/08`** | Scoped diffs only + Decision-First Summary (unless project has an explicit handoff template to fill). |
| **Business Specs, Frozen Schemas, NDA Scopes & Repo Commands** | **Project-Local `AGENTS.md`** | Project contracts, frozen files, excluded paths (e.g., `legacy/`, `private-context/`), `WORKBOARD.md`, and exact test/build scripts always win. |

> Whenever a real contradiction is found (e.g., a repo-local `.codex/config.toml` downgrading the active model or a stale rule conflicting with `rules/03`), follow the stricter quality/security standard, surface `[CONFLICT]` in 1 line in the summary, and ask before editing tracked repo files.

### B. Automatic Non-Destructive Project Bootstrap
When starting work in any **new or unconfigured** project folder, automatically ensure (without dirtying tracked Git files):
1. **Git Excludes:** Run `scripts/install-local-exclude.sh <repo>` so local agent files live only in `.git/info/exclude` (never in `.gitignore` or commits).
2. **Project History Topics:** Create `~/agent-os/project-memory/<project-slug>/topics/` (`00-INDEX.md` .. `05-open-questions-and-handoffs.md`) if absent.
3. **Code GraphRAG (`graphify`):** If code exists and `graphify-out/graph.json` is missing, build the deterministic AST graph (0 LLM tokens).
4. **Hybrid RAG Isolation:** Register/index the project's topics under `confidentiality: "project_internal"` + exact `project_id`.
5. **Hard Boundary:** Auto-setup **never** moves, deletes, or overwrites tracked repository files without explicit user confirmation.

