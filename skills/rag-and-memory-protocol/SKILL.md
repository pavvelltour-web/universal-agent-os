---
name: rag-and-memory-protocol
description: >-
  How to combine the 4 local & live RAG layers (Graphify AST graph, universal-agent-rag
  Hybrid MCP for rules/skills/docs/lessons, Context7/OpenAI live docs, and rg/sg code
  search) for maximum architectural accuracy and minimum token usage.
---

# 4-Layer RAG & Memory Protocol

Use the cheapest, highest-signal layer first before reading raw source files:

## Layer 1 — Code GraphRAG (`graphify`)
- **When:** Understanding architecture, entry points, callers, blast radius, or cross-module links in a repo with `graphify-out/graph.json`.
- **Commands (run from repo root):**
  - `graphify query "<question>" --budget 1500` — scoped subgraph context.
  - `graphify path "<NodeA>" "<NodeB>"` — shortest dependency path.
  - `graphify explain "<SymbolOrModule>"` — focused neighborhood summary.
  - `graphify update .` — free deterministic AST refresh after code edits (0 LLM tokens).
- **Rule:** Treat graph output as a map; always inspect the exact current source lines before editing.

## Layer 2 — Shared Hybrid RAG MCP (`universal-agent-rag` at `http://127.0.0.1:8765/mcp`)
- **Engine:** Qdrant local store + Multilingual Dense ONNX (auto CUDA / CPU) + `Qdrant/bm25` + RRF (`k=60`) + `BAAI/bge-reranker-v2-m3-int8` + pre-ingestion Secret Scrubber.
- **Tools:**
  - `knowledge_search(query, stacks?, doc_types?, project_id?, top_k?)` — hybrid search across Universal Agent OS rules, playbooks, project topics, and project specs/docs. Omit `project_id` for `universal` only; pass exact `project_id` for strictly isolated `project_internal` results.
  - `skill_lookup(task_description, harness?, top_k?)` — find matching installed/custom skills and intact `SKILL.md` cards.
  - `search_memory(query, project_id?, top_k?)` — recall verified bug postmortems, ADRs, and session topics.
  - `save_lesson(project_id, title, content, tags?)` — persist a concise verified root cause/fix as Markdown and immediately index it into Hybrid RAG.
  - `reindex_status()` — inspect corpus counts, scopes, and secret-scrubber stats.
- **Strict Isolation:** Never mix `project_internal` results across unrelated projects.

## Layer 3 — Live Library Docs RAG (`context7` & `openaiDeveloperDocs`)
- **When:** Writing or upgrading code against fast-moving APIs (OpenAI Responses/Agents SDK, Next.js, React, FastAPI, Supabase, Tailwind, aiogram, Flutter, Go/Rust crates).
- Query official live docs rather than relying on stale training memory.

## Layer 4 — Precision Code Search (`rg`, `fd`, `sg`)
- Use `rg -n` for literal/regex search, `fd` for paths, and `sg` (ast-grep) for structural AST matches.
- Read bounded line slices instead of whole multi-thousand-line files.
