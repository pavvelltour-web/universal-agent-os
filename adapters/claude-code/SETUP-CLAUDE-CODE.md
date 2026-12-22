# Setup Guide — Anthropic Claude Code

## Automated Install (Recommended)

- **Windows (PowerShell):** `.\scripts\install.ps1 -Targets claude -Profile lite` (or `-Profile full`)
- **macOS / Linux / WSL:** `./scripts/install.sh --targets claude --profile lite` (or `--profile full`)

## Manual Installation

1. Clone this repository to `~/agent-os/universal-agent-os`:
   ```bash
   mkdir -p ~/agent-os/custom-skills ~/.claude/skills
   git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
   ```
2. Install the compact router as `~/.claude/CLAUDE.md` (or merge into an existing file):
   ```bash
   ln -sf ~/agent-os/universal-agent-os/adapters/claude-code/CLAUDE.md ~/.claude/CLAUDE.md
   ```
3. Link all 10 pack skills and your custom skills into `~/.claude/skills/`:
   ```bash
   for d in ~/agent-os/universal-agent-os/skills/* ~/agent-os/custom-skills/*; do
     [ -d "$d" ] && ln -sfn "$d" "$HOME/.claude/skills/$(basename "$d")"
   done
   ```
4. Merge [mcp.example.json](./mcp.example.json) into `~/.claude.json` so Claude Code shares the exact same `universal-agent-rag`, `context7`, and `openaiDeveloperDocs` MCP servers as Antigravity and Codex.
5. Keep local agent files out of client Git repos without modifying `.gitignore`:
   ```bash
   bash ~/agent-os/universal-agent-os/scripts/install-local-exclude.sh /path/to/repo
   ```

## Recommended Claude Code Subagent Hygiene

- **Tier 0 (`haiku`):** Fast read-only discovery, grep sweeps, log triage.
- **Tier 1–2 (`sonnet`):** Everyday feature builds, tests, dashboards, docs.
- **Tier 3 (`opus`):** Architecture, security/SQL audits, and mandatory fresh read-only Adversarial Critic (`skills/adversarial-code-review/SKILL.md`) before every PR.
