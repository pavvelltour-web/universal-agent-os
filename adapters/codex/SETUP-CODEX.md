# Setup Guide — OpenAI Codex (CLI & Desktop App)

Codex reads `~/.codex/AGENTS.md` globally, merges project-local `AGENTS.md`, discovers skills in `~/.agents/skills/` and `~/.codex/skills/`, and reads settings/profiles/MCPs from `~/.codex/config.toml`.

## Automated Install (Recommended)

- **Windows (PowerShell):** `.\scripts\install.ps1 -Targets codex -Profile lite` (or `-Profile full` for Local Hybrid RAG MCP)
- **macOS / Linux / WSL:** `./scripts/install.sh --targets codex --profile lite` (or `--profile full`)

## Manual Installation

1. Clone this repository to `~/agent-os/universal-agent-os`:
   ```bash
   mkdir -p ~/agent-os/custom-skills ~/.codex ~/.agents/skills
   git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
   ```
2. Install the compact router as `~/.codex/AGENTS.md`:
   ```bash
   ln -sf ~/agent-os/universal-agent-os/adapters/codex/AGENTS.md ~/.codex/AGENTS.md
   ```
3. Link all 10 skills + your custom skills into `~/.agents/skills/`:
   ```bash
   for d in ~/agent-os/universal-agent-os/skills/* ~/agent-os/custom-skills/*; do
     [ -d "$d" ] && ln -sfn "$d" "$HOME/.agents/skills/$(basename "$d")"
   done
   ```
4. Configure **1,000,000-token context window + 4-tier unit-economics profiles + MCPs** in `~/.codex/config.toml` using [config.example.toml](./config.example.toml).
   - **Important:** `model_context_window = 1000000` and `model_auto_compact_token_limit = 900000` **must stay at the top root level** of `config.toml` (before any `[section]`). Putting them inside `[profiles.*]` triggers a `configWarning` and reverts context to stock `200k–272k`.
   - Use profiles cleanly:
     - `codex --profile fast` — Tier 0 discovery / log triage
     - `codex --profile worker` — Tier 1 subagents / routine tests
     - `codex` (or `--profile builder`) — Tier 2 default everyday engineering
     - `codex --profile critic` — Tier 3 architecture / security / mandatory Adversarial Critic
5. Exclude local agent files from client Git repos without touching `.gitignore`:
   ```bash
   bash ~/agent-os/universal-agent-os/scripts/install-local-exclude.sh /path/to/repo
   ```
6. Verify zero warnings and active 1M context:
   ```bash
   python3 ~/agent-os/universal-agent-os/scripts/doctor.py
   ```
