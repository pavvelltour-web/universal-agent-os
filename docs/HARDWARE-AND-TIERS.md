# Hardware Requirements, Scaling Tiers & Performance Guide

Universal Agent OS is modular by design: **you only pay RAM/disk for the layers you actually enable**.

---

## Tiered Hardware Matrix

| Profile | Minimum Hardware | Recommended Hardware | Disk Footprint | Background RAM | What Runs Locally |
|---|---|---|---|---|---|
| **Tier 1 — Lite** (`--profile lite`) | 4 GB RAM, 2-core CPU, any OS, Python 3.10+ | 8 GB RAM | ~2 MB | **0 MB** | Rules (`01..08`), Playbooks (`01..05`), 10 Skills, `PreToolUse` Safety Hook, 1M Codex + 4 Profiles, Cloud Docs MCPs |
| **Tier 2 — Standard** (`lite` + CLIs) | 8 GB RAM, 2-core CPU, SSD | 16 GB RAM | ~300 MB | **0 MB** | Everything in Tier 1 + `graphify` AST graphs (0 LLM tokens), `rg`, `ruff`, `gitleaks`, `semgrep`, `actionlint` |
| **Tier 3 — Full CPU** (`--profile full`) | 16 GB RAM, 4-core CPU (AVX2 / Apple Silicon NEON), Python 3.11+ | 16–32 GB RAM, NVMe SSD | ~1.5 GB (venv + ONNX models + Qdrant) | ~1.5–2.2 GB while daemon runs | Everything in Tier 2 + Shared Local Hybrid RAG MCP (`127.0.0.1:8765/mcp`) serving Antigravity, Codex & Claude Code concurrently |
| **Tier 4 — Pro GPU** (`--profile full --gpu`) | 16 GB RAM + NVIDIA CUDA GPU (>= 4 GB VRAM) | 32 GB RAM + RTX 3050 / 3060 / 4060+ (8 GB+ VRAM), NVMe SSD | ~2.5 GB (incl. CUDA ONNX libs) | ~1.5 GB RAM + ~1 GB VRAM | GPU-accelerated multilingual embeddings for rapid indexing of thousands of docs across 10+ isolated projects |

---

## How Hardware Affects Speed & What Changes When You Upgrade

1. **Lite → Standard (+ `graphify` & security CLIs):**
   - **Zero extra background RAM.**
   - `graphify` builds deterministic AST graphs in 1–5 seconds with **0 LLM tokens**, cutting the number of raw source files agents need to read to understand a codebase.
   - Local `gitleaks` + `semgrep` + `actionlint` catch credential leaks and security flaws locally before a PR is ever opened.
2. **Standard → Full CPU (+ Local Hybrid RAG MCP):**
   - **First run:** downloads ~320 MB of ONNX models once into `~/agent-os/rag-data/models` (persistent across reboots — never cached in `/tmp`).
   - **Health endpoint (`/health`):** `< 10 ms` warm latency (SQLite-only metadata check — zero filesystem `stat()` blocking).
   - **Hybrid search latency:** ~2–12 s depending on CPU cores and candidate count (runs dense + BM25 + RRF + `BAAI/bge-reranker-v2-m3-int8` cross-encoder).
   - **Verified Retrieval Quality** on the 13-query golden benchmark ([rag/eval-queries-template.jsonl](../rag/eval-queries-template.jsonl)):
     - **`Recall@5 = 1.000`** (target `>= 0.90`)
     - **`MRR@5 = 0.821`** (target `>= 0.75`)
     - **`0%` cross-project leakage** across isolated `project_internal` scopes
     - **`7/7` secret-scrubber pass**
3. **Full CPU → Pro GPU (`--gpu`):**
   - Dense passage indexing (`--index-core` / `--index-projects`) speeds up dramatically on NVIDIA CUDA GPUs when indexing 1,000+ Markdown files / 15,000+ chunks.
   - Note: `BAAI/bge-reranker-v2-m3-int8` stays on CPU AVX2/NEON by default to avoid ONNX INT8 CUDA↔CPU memcpy overhead. You can override models via environment variables (`RAG_DENSE_MODEL`, `RAG_RERANK_MODEL`, `RAG_ONNX_PROVIDERS`).
4. **Storage Speed Tip (Especially on Windows):**
   - Always keep active repositories, `.venv`, and `rag-data/` on a **local NVMe SSD** (on Windows + WSL2, prefer native WSL ext4 `~/dev/` over `/mnt/<drive>/` external or Windows mounts for 5×–10× faster installs, indexing, and builds).
