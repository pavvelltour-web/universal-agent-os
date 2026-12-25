<div align="center">

# Universal Agent OS

**One Cross-Platform Engineering Harness, 10 Validated Skills, Safety Guard & Local Hybrid RAG MCP**  
for **OpenAI Codex**, **Google Antigravity**, and **Anthropic Claude Code**

[English](./README.md) · [**Русский**](./README.ru.md) · [**Agent Auto-Install**](./AGENT-INSTALL.md) · [llms.txt](./llms.txt) · [Architecture](./docs/ARCHITECTURE.md) · [Hardware Tiers](./docs/HARDWARE-AND-TIERS.md)

[![CI](https://github.com/pavvelltour-web/universal-agent-os/actions/workflows/ci.yml/badge.svg)](https://github.com/pavvelltour-web/universal-agent-os/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![OS: Windows | macOS | Linux](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-brightgreen.svg)](#way-2--human-1-command-install-windows-macos-linux)
[![Harnesses: Codex | Antigravity | Claude Code](https://img.shields.io/badge/Harnesses-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code-7c3aed.svg)](#whats-included)

</div>

---

## Install in 10 Seconds

### Way 1 — Copy-Paste Prompt for Your AI Agent (Fastest)

Open **OpenAI Codex**, **Google Antigravity**, or **Claude Code** and paste either prompt below — the agent automatically inspects your OS/RAM/GPU, recommends `lite` vs `full`, creates backups, installs, and verifies with `doctor.py`.

**English prompt (click Copy):**
```text
Install Universal Agent OS from https://github.com/pavvelltour-web/universal-agent-os — follow AGENT-INSTALL.md: inspect my OS/RAM/GPU and installed harnesses, recommend Lite vs Full, run dry-run first, install safely with backups, and verify everything with scripts/doctor.py.
```

**Промпт на русском (просто скопируй и отправь агенту):**
```text
Установи мне Universal Agent OS из https://github.com/pavvelltour-web/universal-agent-os — действуй строго по AGENT-INSTALL.md: проверь мою ОС/RAM/GPU и установленные харнессы, порекомендуй Lite или Full, сначала сделай dry-run, аккуратно установи с бэкапами и проверь через scripts/doctor.py.
```

> **For AI Agents Reading This Repo:** Jump straight to [**AGENT-INSTALL.md**](./AGENT-INSTALL.md) (or [**llms.txt**](./llms.txt)) for the deterministic 5-step autonomous installation runbook. Never overwrite configs without backup, always run `--dry-run` / `-DryRun` first, and verify with `scripts/doctor.py`.

### Way 2 — Human 1-Command Install (Windows, macOS, Linux)

Choose **`lite`** (0 MB background RAM, installs in 10 s — rules, 10 skills, safety guard, 1M Codex + 4 profiles) or **`full`** (adds the shared local Hybrid RAG MCP daemon with automatic OS startup). Every installer creates timestamped `*.bak-*` backups before touching any config.

#### Windows 10 / 11 (PowerShell — No Admin Rights Needed)
```powershell
git clone https://github.com/pavvelltour-web/universal-agent-os.git "$HOME\agent-os\universal-agent-os"; cd "$HOME\agent-os\universal-agent-os"
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite
# Want Local Hybrid RAG MCP too? Use: -Profile full   (add -Gpu for NVIDIA CUDA)
```
Full guide (+ WSL2 Pro setup): [docs/INSTALL-WINDOWS.md](./docs/INSTALL-WINDOWS.md)

#### macOS (Apple Silicon M1–M4 & Intel)
```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os && cd ~/agent-os/universal-agent-os
./scripts/install.sh --profile lite
# Want Local Hybrid RAG MCP (with launchd auto-start)? Use: --profile full
```
Full guide: [docs/INSTALL-MACOS.md](./docs/INSTALL-MACOS.md)

#### Linux (Ubuntu / Debian / Arch / WSL2)
```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os && cd ~/agent-os/universal-agent-os
./scripts/install.sh --profile lite
# Want Local Hybrid RAG MCP (with systemd --user)? Use: --profile full  (add --gpu for NVIDIA CUDA)
```
Full guide: [docs/INSTALL-LINUX.md](./docs/INSTALL-LINUX.md)

#### Standalone Skills Only
All 10 skills live at standard `skills/<name>/SKILL.md` paths — symlink any folder into `~/.agents/skills/`, `~/.codex/skills/`, `~/.claude/skills/`, or point Antigravity `~/.gemini/config/skills.json` at `skills/`. Verify anytime with `python3 scripts/doctor.py` (`python scripts/doctor.py` on Windows).

---

## Verified Numbers & Engineering ROI

Every figure below is measured on this codebase or enforced directly by [CI](./.github/workflows/ci.yml):

| Metric | Stock Agent | With Universal Agent OS | Why It Matters |
|---|---|---|---|
| **Codex Context Window** | `200k–272k` tokens (often resets) | **`1,000,000` tokens** (`900k` auto-compact, `0` warnings) | **3.7×–5× longer memory** across every repo without premature compaction |
| **Always-On Rule Footprint** | Bloated `25–60 KB` files silently cut | **`< 4.5 KB` L0 router** (`5×+` below Antigravity's `24 KB` cap) | **0% silent rule truncation**; deep rules & 10 skills load only on demand |
| **Model Quota Efficiency** | One expensive model for everything | **4-Tier Unit-Economics (`Tier 0..3`)** | Fast cheap models handle search/logs; **mandatory Tier-3 Critic** guards PRs |
| **AST Architecture Mapping** | Reading dozens of raw files per prompt | **`graphify` AST graph (`0` LLM tokens)** | Faster symbol/caller tracing with dramatically lower token burn |
| **Local Hybrid RAG Quality** | No shared cross-tool memory | **`Recall@5 = 1.000`**, **`MRR@5 = 0.821`**, **`< 10 ms` `/health`** | Proven on [13-query multilingual eval](./rag/eval-queries-template.jsonl) across RU/EN/code |
| **Multi-Client Security** | Shared memory risks leaking NDA data | **`0%` cross-project leaks**, **`7/7` pre-write secret blocks**, **CSRF/Host lock** | `.env`, keys, JWTs, DB URLs blocked before touching disk or Qdrant |
| **Client Git Hygiene** | `AGENTS.md` / `.claude/` pollute PRs | **`0` tracked agent files** by default (`.git/info/exclude`) | Clean PR diffs on commercial/client repos without editing `.gitignore` |
| **Codebase Cleanliness** | Unchecked scripts & drift | **100% of source files `<= 300` lines**, 22 unit tests, 3-OS + gitleaks CI | Practices the exact `rules/01` clean-code invariants it teaches |

---

## Business Logic: How the Agent Thinks & Operates

Universal Agent OS isn't just a prompt file — it encodes a **strict engineering operating model** built for real commercial delivery:

1. **Clarify Deeply Once → Execute End-to-End:** Before ambiguous or multi-module work, the agent asks one tight batch of concrete clarifying questions; once aligned, it builds, tests, reviews, and ships without nagging.
2. **Decision-First Summary Format:** Every major response leads with **chosen approach + WHY**, alternatives & trade-offs, explicit `[CRITICAL]` / `[HIGH]` risks, and exact verified command outputs — zero fake *"all done!"* claims.
3. **4-Tier Unit-Economics + Mandatory Independent Critic:**
   - **Tier 0 (`fast`):** discovery, grep, log triage, boilerplate.
   - **Tier 1 (`worker`):** parallel subagents, read-only surveys, routine unit tests, doc drafts.
   - **Tier 2 (`builder`, default):** everyday features, APIs, DB flows, UI dashboards.
   - **Tier 3 (`critic`):** architecture, SQL/RLS/concurrency/security audits, and a **mandatory fresh read-only Adversarial Critic** (`VERDICT: APPROVE`, `0 P0 / 0 P1`) before shipping major changes.
4. **Zero Unsolicited Refactoring (KISS Welcome):** Never burns tokens rewriting untouched working code outside scope; proposing a simpler architecture that hits the business goal with less complexity is actively encouraged.
5. **Objective Stack Selection:** Evaluates real technical & business constraints (latency, IoT/hardware protocols, type safety, ops simplicity) across Python, TypeScript, Go, Rust, Kotlin, Swift, Flutter, PostgreSQL/SQLite — never defaults lazily to JavaScript.
6. **Strict Conflict Precedence:** If an old project repo has outdated `AGENTS.md` or `.codex/config.toml` rules:
   - **Global Universal Agent OS wins** on security (`gitleaks`/`semgrep`), zero weakened gates (`@ts-ignore`/`--no-verify`), live model tiers, and mandatory Tier-3 Critic.
   - **Project-local `AGENTS.md` wins** on business specs, frozen contracts/schemas, NDA exclusions, and exact repo build/test commands.

---

## Visual Architecture & Decision Maps

### 1. Closed-Loop Engineering Pipeline

```mermaid
flowchart TD
    P["Developer Prompt (Codex / Antigravity / Claude Code)"] --> C["1. Clarify Deeply Once (if ambiguous)"]
    C --> L0["2. L0 Router (< 4.5 KB) + 4-Layer Navigation"]
    L0 --> N1["Graphify AST (0 LLM tokens)"]
    L0 --> N2["Shared Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    L0 --> N3["Live Docs MCP (Context7 + OpenAI Docs)"]
    L0 --> N4["Precision Search (rg / fd / sg)"]
    N1 & N2 & N3 & N4 --> B["3. Tier-2 Builder: Scoped FP+OOP Code (0 Unsolicited Refactors)"]
    B --> S["4. Self-Check: Lint + Types + gitleaks + semgrep + audit + Tests"]
    S --> CR["5. Tier-3 Independent Critic (VERDICT: APPROVE, 0 P0 / 0 P1)"]
    CR -->|"REJECT"| B
    CR -->|"APPROVE"| CI["6. PR + CI Babysitter (100% Green) -> Update Project History Topics"]
```

### 2. Which Profile Should You Choose?

```mermaid
flowchart LR
    START["Inspect Your Machine"] --> Q1{"RAM >= 16 GB?"}
    Q1 -->|"No (< 16 GB) or want 0 background RAM"| LITE["Install: Lite Profile (~2 MB disk, 0 MB RAM)"]
    Q1 -->|"Yes (>= 16 GB)"| Q2{"NVIDIA CUDA GPU >= 4 GB VRAM?"}
    Q2 -->|"No (CPU / Apple Silicon)"| FULL["Install: Full Profile (CPU / NEON Hybrid RAG)"]
    Q2 -->|"Yes (Linux / Windows CUDA)"| GPU["Install: Full + --gpu / -Gpu (GPU-Accelerated RAG)"]
    LITE --> OPT["Optional: Add graphify + rg + gitleaks (0 background RAM)"]
```

### 3. Single Local Brain Across All 3 Harnesses

```mermaid
flowchart LR
    AGY["Google Antigravity (Plugin + Safety Hook)"] --> CORE["~/agent-os/universal-agent-os (8 Rules, 5 Playbooks, 10 Skills)"]
    CDX["OpenAI Codex (1M Context + 4 Profiles)"] --> CORE
    CC["Claude Code (CLAUDE.md + Skills)"] --> CORE
    AGY & CDX & CC -->|"Streamable HTTP (Host/Origin/JSON locked)"| RAG["Local Hybrid RAG MCP (127.0.0.1:8765/mcp)"]
    RAG --> U["confidentiality: universal (Rules, Skills, Global Lessons)"]
    RAG --> P1["project_internal: project-a (Strictly Isolated)"]
    RAG --> P2["project_internal: project-b (Zero Cross-Leaks)"]
```

Deep dive into storage, CSRF/DNS-rebinding protection, and schema validation: [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md).

---

## Hardware Requirements & Scaling Tiers

Nothing forces heavy hardware — **you only spend RAM/disk on the layers you enable**:

| Tier | Minimum Hardware | Disk / Background RAM | How to Enable | What You Gain |
|---|---|---|---|---|
| **1. Lite** | Any laptop (4 GB RAM, 0 GPU, Python 3.10+) | ~2 MB disk / **0 MB RAM** | `install --profile lite` | 1M Codex context, 4-tier unit-economics, 8 rules, 5 playbooks, 10 skills, `PreToolUse` safety guard, `.git/info/exclude` |
| **2. Standard** | 8 GB RAM, 2+ cores, 0 GPU | ~300 MB disk / **0 MB RAM** | Add `graphify`, `rg`, `gitleaks`, `semgrep`, `actionlint`, `ruff` | Deterministic AST code graph (**0 LLM tokens**) + pre-PR secret, SAST & CI security gates |
| **3. Full CPU** | 16 GB RAM, 4+ cores, Python 3.11+ (`uv`) | ~1.5 GB disk / ~1.5–2.2 GB RAM | `install --profile full` | Shared local Hybrid RAG (`Dense + BM25 + RRF + INT8 Reranker`, `Recall@5 = 1.000`) across all 3 harnesses |
| **4. Pro GPU** | 16–32 GB RAM + NVIDIA CUDA GPU (>= 4 GB VRAM) or Apple Silicon 16 GB+ | ~2.5 GB disk / ~1 GB VRAM | `install --profile full --gpu` | Rapid batch indexing for thousands of docs across 10+ isolated client projects |

Full latency numbers and tuning options: [docs/HARDWARE-AND-TIERS.md](./docs/HARDWARE-AND-TIERS.md).

---

## What to Connect (Required vs Optional MCPs & CLIs)

| Component | Required? | Cost / Runs Where | What It Unlocks |
|---|---|---|---|
| **OpenAI Codex** and/or **Google Antigravity** (or **Claude Code**) | **Required** | Your AI plan | Executes L0 router, 10 skills, 4-tier routing & closed-loop verification |
| **Python 3.10+** (`3.11+` for RAG) & **Git** | **Required** | Free / Local | Safe config merging, `safety_guard.py`, `doctor.py`, `.git/info/exclude` |
| **`universal-agent-rag` MCP** (bundled in `rag-server/`) | Optional (`full`) | Free / 100% Local | `knowledge_search`, `skill_lookup`, `search_memory`, `save_lesson`, `reindex_status` |
| **`Context7` MCP** (`https://mcp.context7.com/mcp`) | Recommended | Free tier / Cloud | Live up-to-date framework docs (Next.js, React, FastAPI, Supabase, Go, Rust) |
| **`openaiDeveloperDocs` MCP** (`https://developers.openai.com/mcp`) | Recommended | Free / Cloud | Official live OpenAI API & Codex documentation |
| **`graphify` CLI** (`pip install graphifyy`) | Recommended | Free / Local | Free AST knowledge graph (`graphify query/path/explain/update`) |
| **`gitleaks`, `semgrep`, `actionlint`, `ruff`, `rg`** | Recommended | Free / Local | Automated pre-PR security, lint & fast search gates |

---

## What's Included

- **8 Modular Rules ([rules/01–08](./rules/)):** FP+OOP clean code limits (`<= 300` lines/file, `<= 40` lines/fn, complexity `<= 10`), DB/API concurrency & lock ordering, OWASP/SSRF/HMAC security gates, model seniority, skill onboarding, flexible Git hygiene, Project History Topics + CI babysitters, and objective stack selection + unit-economics + conflict precedence.
- **5 Playbooks ([playbooks/01–05](./playbooks/)):** Multi-stack idioms (TS, Python, Go, Rust, Kotlin, Swift, PostgreSQL), deep research/audits (`CONFIRMED/DOWNGRADED/REFUTED`), decision-grade dashboards, 1:1 doc fact-checking, and atomic zero-downtime CI/CD with rollback.
- **10 Validated Skills ([skills/](./skills/)):**
  1. `adversarial-code-review` — independent Tier-3 P0/P1/P2 review (`APPROVE`/`REJECT`)
  2. `dashboard-architect` — executive/operational dashboards, honest charts, 5 UX states
  3. `deep-research-verifier` — multi-track primary-source verification
  4. `docs-fact-checker` — 1:1 README/PRD/ADR verification against live code
  5. `project-memory-and-babysitter` — 6 persistent Project History Topics + CI babysitting
  6. `skill-router-and-authoring` — onboarding & authoring custom skills across 3 harnesses
  7. `rag-and-memory-protocol` — 4-layer navigation order to minimize token burn
  8. `safe-review-and-release` — release readiness, tenant isolation & rollback checklist
  9. `stack-nextjs-react` — Next.js App Router, React 19, TypeScript, Postgres/Supabase checklist
  10. `stack-python-bots` — Python 3.12+, FastAPI, Telegram bots, SQLite WAL & backup safety
- **Configurable `PreToolUse` Safety Guard ([hooks/safety_guard.py](./hooks/safety_guard.py)):** Prompts confirmation before `rm -rf`/`-fr ~`, `git reset --hard`, `git push --force`, `git clean -fd`/`-df`, `Remove-Item C:\ -Recurse`, `DROP TABLE`, prod deploys, live DB migrations, or bulk broadcasts — with 4 boolean toggles right at the top of the file.
- **Per-Project Bootstrap (`scripts/bootstrap-project.sh` / `.ps1`):** Adds `.git/info/exclude`, scaffolds 6 Project History Topics in `~/agent-os/project-memory/<slug>/topics/`, and builds a free AST Graphify graph with **0 dirty Git files**.
- **Codex 4-Tier Profiles ([adapters/codex/config.example.toml](./adapters/codex/config.example.toml)):**
  ```bash
  codex --profile fast    # Tier 0: discovery, grep sweeps, log triage, boilerplate
  codex --profile worker  # Tier 1: parallel subagents, read-only surveys, routine tests
  codex                   # Tier 2 (default / --profile builder): everyday features & APIs
  codex --profile critic  # Tier 3: architecture, SQL/security audit, mandatory Critic
  ```
- **Clean Uninstaller (`scripts/uninstall.sh` / `.ps1`):** Ownership-checked unlink + stops the local RAG daemon while preserving your `project-memory/`, `custom-skills/`, and `*.bak-*` config backups.

---

## Indexing Your Own Projects in Hybrid RAG (Optional)

Edit `~/agent-os/rag-data/projects.json` (copied from [rag-server/projects.example.json](./rag-server/projects.example.json)), stop the RAG daemon, index, and restart:

```bash
# macOS / Linux
~/agent-os/universal-agent-os/rag-server/.venv/bin/python ~/agent-os/universal-agent-os/rag-server/server.py --index-projects

# Windows
"$HOME\agent-os\universal-agent-os\rag-server\.venv\Scripts\python.exe" "$HOME\agent-os\universal-agent-os\rag-server\server.py" --index-projects
```

Every document passes through `scrubber.py` **before** chunking or writing — `.env`, private keys, JWTs, API keys, and DB URLs with passwords are hard-blocked.

---

## Self-Verification & CI

Every push and pull request is verified on **Ubuntu, macOS, and Windows** via [.github/workflows/ci.yml](./.github/workflows/ci.yml):

```bash
node scripts/validate-pack.mjs       # Validates <= 24 KB rules, 10 skills, JSON/JSONL, links, LF scripts & secrets
python3 scripts/doctor.py            # Verifies Antigravity, Codex 1M root placement, Claude & RAG /health
ruff check --config rag-server/pyproject.toml rag-server scripts hooks
(cd rag-server && pytest -v)         # 22 unit tests: scrubber, manifest, schema, HTTP CSRF/Host security, merger, safety guard
```

## License

[MIT](./LICENSE) — use, fork, and adapt freely for personal or commercial engineering workflows.
