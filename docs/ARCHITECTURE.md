# Architecture Deep Dive — Universal Agent OS

This document explains how Universal Agent OS eliminates rule truncation, context collapse, token waste, and cross-project leaks across **OpenAI Codex**, **Google Antigravity**, and **Anthropic Claude Code**.

---

## 1. Three-Layer Progressive Memory Architecture

| Layer | Location | Size Budget | Loaded When | Purpose |
|---|---|---|---|---|
| **Layer 0 (Always-On Router)** | `adapters/*/AGENTS.md` / `CLAUDE.md` | **< 4.5 KB** (`< 24 KB` cap) | Every session | Core invariants, 4-tier model routing, conflict precedence, index of modules |
| **Layer 1 (On-Demand Doctrine & Skills)** | `rules/01..08`, `playbooks/01..05`, `skills/*/SKILL.md` (10 skills) | Loaded selectively | Only when task matches trigger | Deep FP+OOP limits, concurrency, OWASP/SSRF, dashboards, docs fact-checking, CI/CD |
| **Layer 2 (Persistent Project Memory & Hybrid RAG)** | `~/agent-os/project-memory/<slug>/topics/` + `rag-server/` (`127.0.0.1:8765/mcp`) + `graphify-out/` | Unlimited (indexed outside prompt) | Queried via MCP / CLI | Cross-session institutional memory, isolated project specs, deterministic AST graphs |

---

## 2. Four-Layer Navigation Order (Maximum Signal, Minimum Tokens)

Before dumping large raw files into context, agents follow a strict cost-ordered funnel:

1. **AST Code Graph (`graphify`):** `graphify query "<question>" --budget 1500` / `path` / `explain` / `update .` — deterministic structural map using **0 LLM tokens**.
2. **Local Hybrid RAG MCP (`universal-agent-rag`):** 5-stage retrieval pipeline:
   - Stage 1: Metadata pre-filter (`confidentiality = "universal"` OR exact matching `project_internal` + `project_id`)
   - Stage 2: Dual candidate generation — Multilingual Dense ONNX (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, 384-dim) + Sparse `Qdrant/bm25` (top-30 each)
   - Stage 3: Reciprocal Rank Fusion (`RRF`, `k=60`, top-16)
   - Stage 4: Cross-Encoder Reranking (`BAAI/bge-reranker-v2-m3-int8` on CPU AVX2/NEON to avoid CUDA↔CPU memcpy stalls)
   - Stage 5: Defense-in-depth post-filter guaranteeing **0% cross-project leakage**
3. **Live Library Docs MCP (`context7` & `openaiDeveloperDocs`):** Up-to-date framework/SDK APIs so models never hallucinate deprecated methods.
4. **Precision Search (`rg`, `fd`, `sg`):** Bounded line slices rather than reading 3,000-line files end-to-end.

---

## 3. Why Codex Context Stays Locked at 1,000,000 Tokens

In OpenAI Codex (`codex app-server`), placing `model_context_window` or `model_auto_compact_token_limit` inside a `[profiles.*]` block triggers a `configWarning` and silently falls back to the stock window (`200k–272k`).

`scripts/merge_configs.py` enforces that both keys are written **strictly at the root top-level** of `~/.codex/config.toml` (before any `[section]`). That way:
- Every workspace and every profile (`fast`, `worker`, `builder`, `critic`) inherits **`1,000,000` context / `900,000` auto-compact** cleanly with **`warnings = 0`**.
- Project-local `.codex/config.toml` files remain completely untouched in Git (`diff = []`) while still inheriting the global 1M context window.

---

## 4. Strict Conflict Precedence (Global vs Project Rules)

When a repository contains older local `AGENTS.md` or `.codex/config.toml` instructions:

| Dimension | Winner | Reason |
|---|---|---|
| Security, secret hygiene, zero weakened gates (`rules/03`) | **Global Universal Agent OS** | Stale project docs must never disable `gitleaks`/`semgrep` or allow `@ts-ignore`/`--no-verify` |
| Mandatory Tier-3 Adversarial Critic & verification proof | **Global Universal Agent OS** | Guarantees independent review (`0 P0 / 0 P1`) even when project docs omit it |
| Live model tiers (`Tier 0..3`, `rules/08`) | **Global Universal Agent OS** | Old model names in project docs are mapped to current live tier equivalents |
| Business specs, frozen contracts, NDA paths, build/test scripts | **Project-Local `AGENTS.md`** | Domain requirements, frozen schemas, and exact repo commands always take priority |

---

## 5. Security & Privacy Architecture

1. **Pre-Ingestion & Pre-Write Secret Scrubber (`rag-server/scrubber.py`):** Hard-blocks `.env`, `.pem`, `.key`, private keys, OpenAI/Anthropic/GitHub/AWS/Google/Slack/Telegram tokens, JWTs, DB URLs with passwords, and high-entropy assignments BEFORE writing `save_lesson` files to disk, chunking, or Qdrant upsert.
2. **Localhost MCP CSRF & DNS-Rebinding Lock (`rag-server/server.py` + `rag-server/tools.py`):** Validates `Host` (`127.0.0.1` / `localhost` / `[::1]`), rejects non-localhost `Origin` headers (`403`), enforces `Content-Type: application/json` on `POST /mcp` (`415`), and validates all tool arguments against JSON Schema before dispatch.
3. **Strict Multi-Project Isolation & Zero Zombie Chunks (`rag-server/engine.py` + `rag-server/manifest.py`):** Universal docs use `confidentiality: "universal"`. Every project's topics and repo specs use `confidentiality: "project_internal"` + exact `project_id`. Queries without `project_id` never see any `project_internal` chunk; queries with `project_id = "A"` can never retrieve `project_id = "B"`. Deleted files are pruned automatically on re-index.
4. **Zero Repo Pollution by Default:** `scripts/install-local-exclude.sh` / `.ps1` writes patterns to `.git/info/exclude` (machine-local only — never edits tracked `.gitignore` and never leaks agent files into client PRs).
5. **Configurable `PreToolUse` Safety Guard (`hooks/safety_guard.py`):** Intercepts destructive Git/disk/SQL commands (including `rm -rf`/`-fr`, `git clean -fd`/`-df`, both `Remove-Item` argument orders), production deploys, live DB migrations, and bulk client broadcasts with 4 boolean toggles at the top of the file.
