<div align="center">

# Universal Agent OS

**Production-Grade AI Engineering Harness, 10 Cross-Harness Skills, Safety Guard & Local Hybrid RAG MCP**  
for **OpenAI Codex**, **Google Antigravity**, and **Anthropic Claude Code**

[English](./README.md) · [**Русский**](./README.ru.md) · [Architecture](./docs/ARCHITECTURE.md) · [Hardware Tiers](./docs/HARDWARE-AND-TIERS.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![OS: Windows | macOS | Linux](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-brightgreen.svg)](#quick-start-windows-macos-linux)
[![Harnesses: Codex | Antigravity | Claude Code](https://img.shields.io/badge/Harnesses-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code-7c3aed.svg)](#whats-included)

</div>

---

## Why Universal Agent OS Beats Stock Agent Setups

Out of the box, coding agents suffer from five recurring failure modes: **silent rule truncation**, **context-window collapse** (Codex defaulting to 200k–272k instead of 1M), **token-burning unsolicited refactoring**, **single-pass "all done!" hallucinations**, and **cross-project context leaks or dirty Git commits**.

**Universal Agent OS** fixes all five with one reproducible, cross-platform setup:

| Failure Mode (Stock Agent) | Universal Agent OS Solution | Measured / Architectural Impact |
|---|---|---|
| **Silent rule truncation** (>24 KB prompt bloat) | **3-Layer Progressive Memory:** `< 4 KB` always-on L0 router + on-demand `rules/01..08`, `playbooks/01..05`, and 10 `SKILL.md` cards | **0% silent rule loss**; stays well under Antigravity's 24 KB / 20K-token cap |
| **Codex stuck at 200k–272k context** | Root top-level `model_context_window = 1000000` & `model_auto_compact_token_limit = 900000` (never nested inside `[profiles.*]`) | **3.7×–5× longer working memory** across every workspace with `0` `configWarning`s |
| **Wrong model for the job (burning quota)** | **4-Tier Unit-Economics Routing (`Tier 0..3`)** across Codex profiles (`fast`/`worker`/`builder`/`critic`), Antigravity subagents, and Claude Code | Routine search/tests run on cheap fast models; **mandatory Tier-3 Critic** guards architecture & PRs |
| **Reading whole repos blindly (token burn)** | **4-Layer Navigation:** AST `graphify` (`0` LLM tokens) → Local Hybrid RAG MCP → `Context7` live docs → `rg`/`sg` | Higher architectural accuracy with dramatically fewer raw file reads |
| **"All done!" bugs, broken mobile UI, leaked secrets** | **Closed-Loop Gate:** Lint/Types + `gitleaks`/`semgrep`/`audit` + **Independent Tier-3 Adversarial Critic (`0 P0 / 0 P1`)** + CI Babysitter + `PreToolUse` Safety Hook | Blocks destructive commands, enforces proof over claims, keeps client Git repos clean via `.git/info/exclude` |
| **Memory amnesia across sessions & projects** | **6 Project History Topics** (`~/agent-os/project-memory/<slug>/topics/`) + **Shared Local Hybrid RAG MCP** (`Qdrant` + Multilingual Dense + BM25 + RRF + INT8 Reranker) | Verified golden eval: **`Recall@5 = 1.000`**, **`MRR@5 = 0.821`**, **`0%` cross-project leaks**, **`< 10 ms` `/health`** |

---

## How It Works (Architecture)

```mermaid
flowchart TD
    U["Developer Prompt (Codex / Antigravity / Claude Code)"] --> L0["Layer 0: Compact Router (< 4 KB AGENTS.md / CLAUDE.md)"]
    L0 --> NAV["4-Layer Navigation (Cheapest Signal First)"]
    NAV --> G["1. Graphify AST Graph (0 LLM tokens)"]
    NAV --> R["2. Shared Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    NAV --> C["3. Live Docs MCP (Context7 + OpenAI Docs)"]
    NAV --> S["4. Precision Code Search (rg / fd / sg)"]
    L0 --> L1["Layer 1: On-Demand Rules (01..08), Playbooks (01..05) & 10 Skills"]
    L1 --> BUILD["Tier 2 Builder: Scoped FP+OOP Implementation (0 Unsolicited Refactoring)"]
    BUILD --> CHECK["Self-Check: Lint + Strict Types + gitleaks + semgrep + audit + Tests"]
    CHECK --> CRITIC["Tier 3 Independent Adversarial Critic (VERDICT: APPROVE, 0 P0 / 0 P1)"]
    CRITIC --> CI["PR + CI Babysitter (100% Green) -> Update Project History Topics"]
```

Deep dive into conflict precedence, secret scrubbing, and storage isolation: [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md).

---

## Quick Start (Windows, macOS, Linux)

Choose your installation mode:
- **`lite` profile (recommended first step — 0 background RAM, installs in 10 seconds):** Installs all 8 rules, 5 playbooks, 10 skills, `PreToolUse` Safety Hook, Codex `1M` context + 4 unit-economics profiles, and cloud doc MCPs.
- **`full` profile (adds Shared Local Hybrid RAG MCP server):** Everything in `lite` **plus** local Qdrant + Multilingual ONNX + BM25 + RRF + Cross-Encoder Reranker daemon (`http://127.0.0.1:8765/mcp`) with OS auto-start (`launchd` on macOS, `systemd --user` on Linux/WSL, hidden Startup launcher on Windows).

### Windows 10 / 11 (PowerShell — No Admin Rights Required)

```powershell
git clone https://github.com/pavvelltour-web/universal-agent-os.git "$HOME\agent-os\universal-agent-os"
cd "$HOME\agent-os\universal-agent-os"

# Lite profile (Rules + 10 Skills + Safety Hook + 1M Codex + 4 Profiles):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite

# OR Full profile (+ Local Hybrid RAG MCP Server):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile full
# (Add -Gpu if you have an NVIDIA CUDA GPU)
```

Full Windows + WSL2 guide: [docs/INSTALL-WINDOWS.md](./docs/INSTALL-WINDOWS.md).

### macOS (Apple Silicon M1–M4 & Intel)

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Lite profile:
./scripts/install.sh --profile lite

# OR Full profile (+ Local Hybrid RAG MCP with launchd auto-start):
./scripts/install.sh --profile full
```

Full macOS guide: [docs/INSTALL-MACOS.md](./docs/INSTALL-MACOS.md).

### Linux (Ubuntu / Debian / Arch / WSL2)

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Lite profile:
./scripts/install.sh --profile lite

# OR Full profile (+ Local Hybrid RAG MCP with systemd --user auto-start):
./scripts/install.sh --profile full
# (Add --gpu on NVIDIA CUDA systems)
```

Full Linux & CUDA guide: [docs/INSTALL-LINUX.md](./docs/INSTALL-LINUX.md).

### Use as Standalone Skills Only

Every skill lives cleanly at `skills/<skill-name>/SKILL.md` with validated YAML frontmatter:
- **Antigravity:** point `~/.gemini/config/skills.json` at this repo's `skills/` directory.
- **Codex / Claude Code:** symlink individual folders from `skills/*` into `~/.agents/skills/`, `~/.codex/skills/`, or `~/.claude/skills/`.
- **Preview changes without touching any files:** pass `--dry-run` (`install.sh`) or `-DryRun` (`install.ps1`).
- **Verify installation anytime:** `python3 scripts/doctor.py` (or `python scripts/doctor.py` on Windows).

---

## Hardware Requirements & What Unlocks at Each Tier

Universal Agent OS scales cleanly from a lightweight laptop to a GPU workstation — **nothing forces heavy hardware unless you enable the local RAG daemon**:

| Tier | Minimum Hardware | Extra Disk / RAM | What You Enable | Concrete Improvement |
|---|---|---|---|---|
| **1. Lite** (Rules + Skills + Safety Hook + 1M Codex) | Any laptop (4 GB RAM, 0 GPU, Python 3.10+) | ~2 MB disk, **0 MB background RAM** | `install --profile lite` | 1M Codex context, 4-tier model unit-economics, 10 skills, `PreToolUse` safety guard, clean `.git/info/exclude`, zero unsolicited refactoring |
| **2. Standard** (+ AST Code Graph + Security CLIs) | 8 GB RAM, 2+ cores, 0 GPU | ~300 MB disk, **0 MB background RAM** | Add `graphify`, `rg`, `gitleaks`, `semgrep`, `actionlint`, `ruff` | Deterministic AST code navigation (**0 LLM tokens**) + automated secret/SAST/CI security gates before every PR |
| **3. Full CPU** (+ Local Hybrid RAG MCP) | 16 GB RAM, 4+ CPU cores, Python 3.11+ (`uv`) | ~1.5 GB disk, ~1.5–2.2 GB RAM while daemon runs | `install --profile full` | Shared local semantic + BM25 + cross-encoder search (`Recall@5 = 1.000`) across Codex, Antigravity & Claude Code with strict `project_internal` isolation & secret scrubber |
| **4. Pro GPU** (Fast Multi-Project RAG) | 16–32 GB RAM + NVIDIA CUDA GPU (>= 4 GB VRAM) or Apple Silicon (16 GB+) | ~2–3 GB disk, ~1–2 GB VRAM | `install --profile full --gpu` | Sub-second embedding batches when indexing thousands of docs across 10+ isolated client repositories |

Full breakdown of trade-offs, latency numbers, and optional model swaps: [docs/HARDWARE-AND-TIERS.md](./docs/HARDWARE-AND-TIERS.md).

---

## What to Connect (Required vs Optional Tools & MCPs)

| Integration | Required? | Cost / Location | What It Unlocks |
|---|---|---|---|
| **OpenAI Codex** and/or **Google Antigravity** (or **Claude Code**) | **Required** | Your AI plan | Executes the L0 router, 10 skills, 4-tier unit-economics, and closed-loop verification |
| **Python 3.10+** (`3.11+` for RAG) & **Git** | **Required** | Free / Local | Non-destructive config merging, `safety_guard.py` hook, `doctor.py`, `.git/info/exclude` |
| **`universal-agent-rag` MCP** (included in `rag-server/`) | Optional (`full` profile) | Free / 100% Local (`127.0.0.1:8765`) | Shared Hybrid RAG (`knowledge_search`, `skill_lookup`, `search_memory`, `save_lesson`, `reindex_status`) |
| **`Context7` MCP** (`https://mcp.context7.com/mcp`) | Recommended | Free tier / Cloud | Live up-to-date library docs (Next.js, React, FastAPI, Supabase, Rust, Go) — prevents outdated API hallucinations |
| **`openaiDeveloperDocs` MCP** (`https://developers.openai.com/mcp`) | Recommended | Free / Cloud | Official live OpenAI API & Codex docs |
| **`graphify` CLI** (`pip install graphifyy`) | Recommended | Free / Local | Deterministic AST knowledge graph (`graphify query/path/explain/update`, 0 LLM tokens) |
| **`gitleaks`, `semgrep`, `actionlint`, `ruff`, `rg`** | Recommended | Free / Local | Automated pre-PR secret scanning, SAST, GitHub Actions validation, and fast code search |

---

## What's Included

- **8 Modular Rules (`rules/01`–`08`):** Clean FP+OOP limits (`<= 300` lines/file, `<= 40` lines/fn, complexity `<= 10`), DB/API concurrency & lock ordering, OWASP/SSRF/HMAC security gates, multi-agent model seniority, skill onboarding, flexible Git hygiene, Project History Topics + CI babysitters, and objective stack selection + unit-economics + conflict precedence.
- **5 Deep Playbooks (`playbooks/01`–`05`):** Multi-stack idioms (TS, Python, Go, Rust, Kotlin, Swift, PostgreSQL), multi-track research & cross-examination, decision-grade dashboards, 1:1 doc fact-checking, and atomic zero-downtime CI/CD with rollback.
- **10 Validated Skills (`skills/`):**
  1. `adversarial-code-review` — independent Tier-3 P0/P1/P2 audit with hard `APPROVE`/`REJECT` verdict
  2. `dashboard-architect` — executive/operational dashboards, honest charts, 5 mandatory UX states
  3. `deep-research-verifier` — primary-source verification with `CONFIRMED`/`DOWNGRADED`/`REFUTED` verdicts
  4. `docs-fact-checker` — 1:1 factual verification of READMEs, PRDs, ADRs, and handoffs against live code
  5. `project-memory-and-babysitter` — 6 persistent Project History Topics + PR/post-merge CI babysitting
  6. `skill-router-and-authoring` — authoring & routing custom skills across all 3 harnesses
  7. `rag-and-memory-protocol` — 4-layer navigation order to cut token usage
  8. `safe-review-and-release` — release readiness, tenant isolation, and rollback checklist
  9. `stack-nextjs-react` — Next.js App Router, React 19, TypeScript, Postgres/Supabase checklist
  10. `stack-python-bots` — Python 3.12+, FastAPI, Telegram bots, SQLite WAL & data safety checklist
- **Configurable `PreToolUse` Safety Guard (`hooks/safety_guard.py`):** Prompts confirmation before `rm -rf ~`, `git reset --hard`, `git push --force`, `DROP TABLE`, production deploys, live DB migrations, or client broadcasts — with 4 boolean toggles at the top of the file so you can relax any gate anytime.
- **Per-Project Bootstrap (`scripts/bootstrap-project.sh` / `.ps1`):** One command to add `.git/info/exclude`, scaffold 6 Project History Topics outside the repo, and build an AST Graphify graph with **0 dirty Git files**.
- **Clean Uninstaller (`scripts/uninstall.sh` / `.ps1`):** Reversibly unlinks everything while preserving your backups, custom skills, and project memory.

---

## Codex 4-Tier Unit-Economics Profiles

After running the installer, use Codex with zero wasted quota and a locked **1,000,000-token context window**:

```bash
codex --profile fast    # Tier 0: discovery, grep sweeps, log triage, boilerplate
codex --profile worker  # Tier 1: parallel subagents, module surveys, routine tests
codex                   # Tier 2 (default / --profile builder): everyday features & APIs
codex --profile critic  # Tier 3: architecture, SQL/security audit, mandatory Critic
```

*(Need different model slugs for your OpenAI plan? Run `codex models` or inspect `~/.codex/models_cache.json` and edit the 4 profile blocks in `~/.codex/config.toml` — all playbooks reference abstract `Tier 0..3` roles.)*

---

## Indexing Your Own Projects in Hybrid RAG (Optional)

Edit `~/agent-os/rag-data/projects.json` (copied from [rag-server/projects.example.json](./rag-server/projects.example.json)), then run:

```bash
# macOS / Linux
~/agent-os/universal-agent-os/rag-server/.venv/bin/python ~/agent-os/universal-agent-os/rag-server/server.py --index-projects

# Windows
"$HOME\agent-os\universal-agent-os\rag-server\.venv\Scripts\python.exe" "$HOME\agent-os\universal-agent-os\rag-server\server.py" --index-projects
```

Every document passes through `scrubber.py` before chunking — `.env`, private keys, JWTs, API keys, and DB URLs with passwords are **hard-blocked** and never written to Qdrant.

---

## Verification & Self-Tests

This repository enforces its own rules via [GitHub Actions CI](./.github/workflows/ci.yml):

```bash
node scripts/validate-pack.mjs       # Validates 24 KB rule caps, 10 SKILL.md cards, JSON/JSONL, links & secrets
python3 scripts/doctor.py            # Inspects local harness health, 1M Codex placement & RAG latency
ruff check rag-server scripts hooks  # Zero lint warnings
pytest rag-server/tests              # Unit tests for scrubber, chunker schema, config merger & safety guard
```

## License

[MIT](./LICENSE) — use, fork, and customize freely for personal or commercial workflows.
