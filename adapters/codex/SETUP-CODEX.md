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
6. Verify the requested window, profiles and role files. Check actual capacity in a live session.
   ```bash
   python3 ~/agent-os/universal-agent-os/scripts/doctor.py
   ```

## Named roles

Use the installer for both Lite and Full. For a manual install, run `python scripts/merge_configs.py codex --path "$HOME/.codex/config.toml" --dry-run` from the checkout, then remove `--dry-run` to apply. Add `--with-rag` for Full. The installer options `--no-codex-config` and `-NoCodexConfig` skip both the TOML merge and role creation.

| Role | Profile | Assignment |
|---|---|---|
| `uaos_fast` | fast | File lookup and log triage |
| `uaos_worker` | worker | Investigate dependencies and tests |
| `uaos_builder` | builder | Implement and test a bounded change |
| `uaos_critic` | critic | Independent review in a fresh context |
| `uaos_watch` | fast | Observe a specific revision or task |

Use Python 3.11+ or install `tomli` on Python 3.10. Roles follow your profiles. Check the model names against your account. Restart Codex and open a new thread. Where supported, `codex debug prompt-input` can confirm role descriptions locally. Keep prompt output private.

A role defines instructions and a model preference. Your client controls permissions, delegation and effective limits. Read-only instructions alone do not enforce isolation. [Codex subagent documentation](https://developers.openai.com/codex/subagents/).

Run `python scripts/doctor.py` and look for `Codex roles: 5 unchanged`. A conflict can indicate a manual edit, a link or a profile missing its model or effort. Inspect it before changing anything. Setup backs up managed files before refreshing them. Uninstall removes only unmodified generated role files and retains config.toml.
