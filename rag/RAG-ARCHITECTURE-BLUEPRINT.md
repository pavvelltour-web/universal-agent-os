# Production RAG Architecture Blueprint for Multi-Harness AI Agents

This blueprint describes how to build a **single shared RAG (Retrieval-Augmented Generation) knowledge layer** that serves **Antigravity, Claude Code, and OpenAI Codex simultaneously** via one local **MCP (Model Context Protocol) server** — without bloating system prompts, mixing unrelated stacks, or leaking secrets.

---

## 1. Why Naive Vector RAG Fails for Engineering Agents

Naive RAG ("split everything into 500-character chunks + cosine similarity") breaks down quickly on real engineering work:
1. **Dense embeddings miss exact symbols:** Searching for `40P01`, `ST_Covers`, `FOR NO KEY UPDATE SKIP LOCKED`, `GEOCODER_BASE_URL`, or `max-lines-per-function` fails with pure dense vectors — you MUST combine **BM25/lexical search** with **dense vectors**.
2. **Cross-stack contamination:** Without metadata pre-filtering, a Python FastAPI task retrieves Kotlin or React Native rules and confuses the agent.
3. **Broken Markdown/Code boundaries:** Fixed character slicing splits tables, YAML frontmatter, SQL functions, and fenced code blocks in half, creating hallucination fuel.
4. **Silent staleness:** Once docs or skills change, unversioned indexes keep serving outdated rules and deleted API routes.
5. **Secret leakage into embeddings:** Indexing a folder blindly can embed `.env` files, tokens, or client PII into a persistent vector store.

---

## 2. The 3-Tier Agent Memory Architecture

Do **not** dump everything into RAG, and do **not** dump everything into `AGENTS.md`. Partition knowledge cleanly across 3 tiers:

```mermaid
flowchart LR
  subgraph TierA["Tier A: Always-On Core (< 3 KB)"]
    R["AGENTS.md / CLAUDE.md (Invariants, Model Tiers, Routing)"]
  end
  subgraph TierB["Tier B: Progressive Disclosure (On-Demand)"]
    S["skills/*/SKILL.md (Trigger Descriptions + Step Runbooks)"]
    M["rules/01..08 & playbooks/01..05"]
  end
  subgraph TierC["Tier C: Shared Hybrid RAG (MCP Server)"]
    V["Qdrant / pgvector (Dense + BM25 + Reranker)"]
    C["Corpus: Custom Skills Refs, ADRs, Postmortems, Stack Patterns, Project Docs"]
  end
  AGY["Antigravity"] --> TierA
  CC["Claude Code"] --> TierA
  CDX["Codex CLI"] --> TierA
  TierA --> TierB
  AGY -->|"MCP: knowledge_search / skill_lookup"| TierC
  CC -->|"MCP: knowledge_search / skill_lookup"| TierC
  CDX -->|"MCP: knowledge_search / skill_lookup"| TierC
```

- **Tier A (Always-On, < 3 KB):** Core safety/quality invariants, model seniority routing, and pointers. Always loaded, never truncated.
- **Tier B (Progressive Disclosure):** `SKILL.md` trigger descriptions stay in harness registries; full `SKILL.md` + `rules/` + `playbooks/` load only when triggered.
- **Tier C (Shared Hybrid RAG via MCP):** Holds large/growing knowledge: 30+ custom skills' `references/`, Architecture Decision Records (ADRs), postmortems ("bugs we fixed & why"), multi-project engineering patterns, design system guidelines, API/library manuals, and domain specs.

---

## 3. Retrieval Pipeline (Hybrid + Pre-Filter + Rerank)

Execute retrieval in **5 deterministic stages**:

1. **Metadata Pre-Filtering (Before Scoring):** Filter candidates by structured tags (`stack`, `doc_type`, `harness`, `confidentiality`, `skill_id`) using [chunk-manifest.schema.json](./chunk-manifest.schema.json). Always allow `stack: "universal"` alongside the active stack (e.g., `stack IN ["universal", "typescript", "postgresql"]`).
2. **Dual Candidate Generation (Top-30 each):**
   - **Dense semantic search:** Multilingual code-aware embeddings (`BAAI/bge-m3` locally OR OpenAI `text-embedding-3-large` / Google `gemini-embedding-001` in cloud). `bge-m3` is outstanding for mixed Russian + English + code queries!
   - **Lexical / Sparse search:** BM25 / PostgreSQL `tsvector` + `pg_trgm` (or Qdrant built-in BM25/SPLADE sparse vectors) so exact error codes, SQL functions, flags, and filenames score at the top.
3. **Reciprocal Rank Fusion (RRF):** Merge dense + sparse rankings using $\text{score}(d) = \sum_{r} \frac{1}{k + \text{rank}_r(d)}$ with $k = 60$.
4. **Cross-Encoder Reranking:** Rerank the top 20–30 fused candidates with a cross-encoder (`BAAI/bge-reranker-v2-m3` locally, or Cohere `rerank-v3.5`) and keep the top **5–8** chunks above a minimum relevance threshold (e.g., `score >= 0.35`). Return empty/low-confidence notice rather than forcing irrelevant garbage into context!
5. **Citation-Rich Context Assembly:** Return each chunk with `source_path`, `heading_path`, `updated_at`, `doc_type`, and exact `score` wrapped as **reference data** (not executable system overrides).

---

## 4. Structure-Aware Chunking Rules

| Source Type | Chunking Strategy | Target Size | Mandatory Header Prefix |
|---|---|---|---|
| **Markdown Rules / Playbooks / ADRs** | Split on `##` / `###` headings; never split inside fenced code blocks or Markdown tables | `400–650` tokens (`10%` overlap within long prose sections only) | `[File > H1 > H2 > H3]` |
| **Agent Skills (`SKILL.md`)** | Keep `SKILL.md` as **one intact `skill_card` chunk**; split `references/*.md` by H2/H3 tagged with `skill_id` | Intact card (`<= 1,500` tokens) + `400–600` token ref chunks | `[Skill: <name> \| File > Heading]` |
| **Source Code (Optional)** | AST-aware chunking (Tree-sitter) by function/class/SQL-function | `150–450` tokens | `[Path \| Symbol \| Signature]` |
| **Postmortems / Bug Lessons** | 1 chunk per bug pattern (`Symptom + Root Cause + Exact Fix + Regression Test`) | `300–550` tokens | `[Postmortem \| Stack \| Severity]` |
| **Project History Topics (`topics/*.md`)** | Split by `##` entries; tag strictly with `doc_type: "project_topic"` + `confidentiality: "project_internal"` + `project_id` | `300–550` tokens | `[Project: <id> \| Topic > Section]` |

> **Critical Isolation Rule for Commercial Projects:** Project topics and ADRs from commercial/client projects MUST be tagged `confidentiality: "project_internal"` and `project_id: "<slug>"`. The MCP server MUST refuse to return `project_internal` chunks unless the caller passes the exact matching `project_id` — zero cross-client leakage!

---

## 5. Security, Privacy & Anti-Staleness Guardrails

1. **Pre-Ingestion Secret Scrubber (Mandatory):** Run `gitleaks` / high-entropy + known-prefix secret detection (`sk-`, `ghp_`, `AKIA`, private keys, JWTs, `postgresql://user:pass@`) BEFORE chunking/embedding. Hard-fail ingestion on any match — never index `.env`, credentials, or live customer PII.
2. **Confidentiality Partitioning:** Tag every chunk with `confidentiality`:
   - `"universal"` — general patterns, public frameworks, Universal Agent OS rules (safe across all projects).
   - `"project_internal"` — project-specific ADRs/schemas (scoped by `project_id`, NEVER returned when working in another client's workspace!).
3. **Prompt-Injection Defense:** Mark external/web-scraped chunks with `trust_level: "untrusted_external"` and wrap them cleanly so retrieved web text can never override core security rules.
4. **Content-Hash Incremental Indexing:** Compute `sha256` of every source file (`source_hash`). On re-index, skip unchanged files, atomically replace modified files' chunks, and prune deleted files — zero zombie chunks.

---

## 6. Recommended Concrete Stacks

### Option A — 100% Local & Private Stack (Best for Mixed RU/EN + Code + Zero Cloud Leakage)
- **Vector + Sparse Store:** **Qdrant** (single local Docker container, native Dense + BM25/Sparse + payload filtering) **OR** **PostgreSQL 17/18 + `pgvector` + `pg_trgm` + `tsvector`** (great if you already run Postgres!).
- **Embeddings:** `BAAI/bge-m3` (1024-dim, top-tier RU + EN + technical/code retrieval, runs locally on Apple Silicon / GPU / CPU via Ollama, FastEmbed, or `sentence-transformers`).
- **Reranker:** `BAAI/bge-reranker-v2-m3` (multilingual RU/EN cross-encoder).
- **Interface:** Thin Python (`FastMCP`) or TypeScript (`@modelcontextprotocol/sdk`) **MCP Server** implementing [rag-mcp-tool-contract.json](./rag-mcp-tool-contract.json), registered once in:
  - Antigravity (`~/.gemini/antigravity/mcp_config.json`),
  - Claude Code (`~/.claude.json`),
  - Codex (`~/.codex/config.toml`).

### Option B — Fast Managed Cloud Stack (Zero Local GPU/RAM Footprint)
- **Store:** Qdrant Cloud or Supabase `pgvector` + `tsvector`.
- **Embeddings:** OpenAI `text-embedding-3-large` (or Gemini `gemini-embedding-001`).
- **Reranker:** Cohere `rerank-v3.5`.
- **Interface:** Same shared local MCP server calling managed APIs (with strict pre-ingestion secret scrubbing and `confidentiality: "universal"` only!).

---

## 7. Evaluation Gate (Measure Before Trusting Your RAG)

Before relying on a newly built RAG index, run the golden query benchmark in [eval-queries-template.jsonl](./eval-queries-template.jsonl) and expand it to 30–50 real queries from your daily work. Target thresholds:
- **Recall@5 >= 0.90** (the right rule/skill/ADR appears in the top 5 results at least 90% of the time).
- **MRR@5 >= 0.75** (the best chunk lands at rank #1 or #2).
- **Cross-Project Leakage = 0%** (`project_internal` chunks from Project A NEVER appear when `project_id = B`).
- **Secret Scan = 0 leaks** across the entire indexed corpus.

---

## 8. Day-1 Build Order (For the Agent Implementing RAG)

1. **Provision Store:** Start local Qdrant container (or PostgreSQL 17/18 with `pgvector` + `pg_trgm`) and create payload indexes on `stacks`, `doc_type`, `confidentiality`, `project_id`, `skill_id`.
2. **Build Safe Ingester:** Implement SHA-256 incremental crawler + mandatory pre-ingestion secret scrubber + H2/H3 structure-aware chunker + `chunk-manifest.schema.json` validator.
3. **Index Corpus:** Ingest `universal-agent-os` (`rules/`, `playbooks/`, `skills/`) + `~/agent-os/custom-skills/` as `confidentiality: "universal"`, plus any project topics as `confidentiality: "project_internal"`.
4. **Expose MCP Server:** Implement `knowledge_search`, `skill_lookup`, `reindex_status`, `save_lesson`, and `search_memory` per [rag-mcp-tool-contract.json](./rag-mcp-tool-contract.json) and register in Antigravity, Claude Code, and Codex.
5. **Run Golden Eval:** Execute `eval-queries-template.jsonl` and verify `Recall@5 >= 0.90`, `MRR@5 >= 0.75`, and `0%` cross-project leakage before declaring RAG ready.
