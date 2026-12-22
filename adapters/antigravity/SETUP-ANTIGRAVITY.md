# Setup Guide — Google Antigravity (AGY)

Antigravity automatically discovers rules, skills, and `PreToolUse` hooks from native plugins in `~/.gemini/config/plugins/` and `~/.gemini/config/skills.json`.

## Automated Install (Recommended)

- **Windows (PowerShell):** `.\scripts\install.ps1 -Targets antigravity -Profile lite` (or `-Profile full` to include Local Hybrid RAG MCP)
- **macOS / Linux / WSL:** `./scripts/install.sh --targets antigravity --profile lite` (or `--profile full`)

The installer automatically creates a native Antigravity plugin at `~/.gemini/config/plugins/universal-agent-os/`, wires the `PreToolUse` safety hook with your platform's resolved Python executable, registers `~/agent-os/custom-skills` in `skills.json`, and merges `universal-agent-rag` + `openaiDeveloperDocs` into `mcp_config.json` (with timestamped backups).

## Manual Installation

1. Clone this repository to `~/agent-os/universal-agent-os` and create `~/agent-os/custom-skills`:
   ```bash
   mkdir -p ~/agent-os/custom-skills
   git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
   ```
2. Install as a **native Antigravity plugin** (`~/.gemini/config/plugins/universal-agent-os`):
   ```bash
   mkdir -p ~/.gemini/config/plugins/universal-agent-os/rules ~/.gemini/config/plugins/universal-agent-os/hooks
   ln -sf ~/agent-os/universal-agent-os/adapters/antigravity/plugin.json ~/.gemini/config/plugins/universal-agent-os/plugin.json
   ln -sf ~/agent-os/universal-agent-os/adapters/antigravity/rules/AGENTS.md ~/.gemini/config/plugins/universal-agent-os/rules/AGENTS.md
   ln -sfn ~/agent-os/universal-agent-os/skills ~/.gemini/config/plugins/universal-agent-os/skills
   ln -sf ~/agent-os/universal-agent-os/hooks/hooks.json ~/.gemini/config/plugins/universal-agent-os/hooks.json
   ln -sf ~/agent-os/universal-agent-os/hooks/safety_guard.py ~/.gemini/config/plugins/universal-agent-os/hooks/safety_guard.py
   ```
   *(On Windows, use `scripts/install.ps1` so junctions/hardlinks and `python.exe` path in `hooks.json` are set cleanly.)*
3. Register `~/agent-os/custom-skills` in `~/.gemini/config/skills.json` (see [skills.json.example](./skills.json.example)).
4. Connect MCPs by merging [mcp_config.example.json](./mcp_config.example.json) into `~/.gemini/antigravity/mcp_config.json` (and optionally install the official **Context7** plugin from Antigravity Marketplace).

## Why This Respects Antigravity's Context Budget

- Antigravity enforces a **24 KB per-file cap** and a **20,000-token aggregate rules budget**.
- Keeping the always-on `rules/AGENTS.md` under 4 KB and loading `rules/01..08`, `playbooks/01..05`, and the 10 `skills/*/SKILL.md` progressively ensures **zero silent truncation** and faster, sharper reasoning.
