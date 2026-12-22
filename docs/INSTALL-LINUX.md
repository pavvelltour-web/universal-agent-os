# Installing Universal Agent OS on Linux (Ubuntu / Debian / Arch / WSL2)

Supports native Linux desktops/servers and **WSL2** with optional `systemd --user` auto-start and NVIDIA CUDA acceleration.

---

## Prerequisites

- **Required (Lite Profile):**
  - `git`, `python3` (3.10+), optionally `node` (18+) for `scripts/validate-pack.mjs`
- **Recommended for Full Profile (+ Local Hybrid RAG MCP):**
  - `uv` (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
  - Python 3.11 or 3.12
  - Optional: NVIDIA GPU with CUDA drivers (`--gpu` flag)

---

## One-Command Installation

```bash
git clone https://github.com/pavvelltour-web/universal-agent-os.git ~/agent-os/universal-agent-os
cd ~/agent-os/universal-agent-os

# Preview safely first:
./scripts/install.sh --profile lite --dry-run

# Lite profile (0 background RAM):
./scripts/install.sh --profile lite

# Full profile (+ Local Hybrid RAG MCP on CPU):
./scripts/install.sh --profile full

# Full profile with NVIDIA CUDA acceleration:
./scripts/install.sh --profile full --gpu
```

### Managing the `systemd --user` Service (Full Profile)

```bash
systemctl --user status universal-agent-rag.service
journalctl --user -u universal-agent-rag.service -n 30 --no-pager
curl -s http://127.0.0.1:8765/health
```

*(Note for WSL2: ensure `[boot]\nsystemd=true` is enabled in `/etc/wsl.conf` so `systemctl --user` is active, or run `rag-server/.venv/bin/python rag-server/server.py --serve` manually.)*

---

## Recommended Optional CLIs (Standard Tier)

```bash
# Fast search + Python linting + AST code graph + Security scanners
sudo apt-get update && sudo apt-get install -y ripgrep   # or pacman -S ripgrep
uv tool install ruff
uv tool install graphifyy
uv tool install semgrep
# Install gitleaks & actionlint from GitHub Releases or Homebrew on Linux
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
