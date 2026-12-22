# Installing Universal Agent OS on macOS (Apple Silicon & Intel)

Tested for macOS **Bash 3.2+** and **zsh** — zero GNU-only bashisms, native `launchd` LaunchAgent support for the optional Local Hybrid RAG daemon.

---

## Prerequisites

- **Required (Lite Profile):**
  - Git (`xcode-select --install`)
  - Python 3.10+ (`brew install python@3.12`)
  - Node.js 18+ (`brew install node`) — optional, for `scripts/validate-pack.mjs`
- **Recommended for Full Profile (+ Local Hybrid RAG MCP):**
  - `uv` (`brew install uv`)
  - 16 GB unified memory recommended (Apple Silicon M1–M4 runs INT8 ONNX reranking smoothly on CPU/NEON)

---

## One-Command Installation

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Preview without writing any files:
./scripts/install.sh --profile lite --dry-run

# Install Lite profile (0 background RAM):
./scripts/install.sh --profile lite

# OR install Full profile (+ Local Hybrid RAG MCP with automatic launchd service):
./scripts/install.sh --profile full
```

### Installer Flags
- `--targets antigravity,codex` — install only for selected tools (`all`, `antigravity`, `codex`, `claude`)
- `--no-codex-config` — skip modifying `~/.codex/config.toml`
- `--dry-run` — preview planned actions safely

---

## Managing the macOS `launchd` RAG Service (Full Profile)

The installer creates and loads `~/Library/LaunchAgents/com.universal-agent-os.rag.plist`:

```bash
# Check health & latency
curl -s http://127.0.0.1:8765/health

# View logs
tail -f ~/agent-os/rag-data/rag-server.log

# Restart daemon after re-indexing your projects
launchctl kickstart -k "gui/$(id -u)/com.universal-agent-os.rag"
```

---

## Recommended Optional CLIs (Standard Tier)

```bash
brew install ripgrep gitleaks semgrep actionlint ruff
uv tool install graphifyy   # or: pip3 install graphifyy
```

## Bootstrap Any Repository & Verify

```bash
bash ~/agent-os/universal-agent-os/scripts/bootstrap-project.sh ~/dev/my-project
python3 ~/agent-os/universal-agent-os/scripts/doctor.py
```

## Uninstall

```bash
~/agent-os/universal-agent-os/scripts/uninstall.sh
```
