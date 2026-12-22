# Installing Universal Agent OS on Windows 10 / 11

Works natively in **PowerShell 5.1 or PowerShell 7+** without Administrator privileges or Developer Mode (uses NTFS Junctions). Optionally pairs seamlessly with **WSL2 (Ubuntu)** for faster NVMe builds and Linux CUDA acceleration.

---

## Prerequisites

- **Required (Lite Profile):**
  - Git (`winget install Git.Git`)
  - Python 3.10+ (`winget install Python.Python.3.12`) — check **"Add Python to PATH"**
  - Node.js 18+ (`winget install OpenJS.NodeJS.LTS`) — optional, for `scripts/validate-pack.mjs`
- **Recommended for Full Profile (+ Local Hybrid RAG MCP):**
  - Python 3.11 or 3.12 + `uv` (`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`)
  - 16 GB RAM (CPU mode) or NVIDIA CUDA GPU >= 4 GB VRAM (`-Gpu`)

---

## Option A — Native Windows Installation (Fastest)

```powershell
git clone https://github.com/pavvelltour-web/universal-agent-os.git "$HOME\agent-os\universal-agent-os"
cd "$HOME\agent-os\universal-agent-os"

# Preview changes safely without modifying any file:
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite -DryRun

# Install Lite profile (Rules + 10 Skills + Safety Hook + 1M Codex + 4 Profiles):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile lite

# OR install Full profile (+ Local Hybrid RAG MCP Server on http://127.0.0.1:8765/mcp):
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Profile full
```

### Installer Flags
- `-Targets antigravity,codex` — install only for selected tools (`all`, `antigravity`, `codex`, `claude`)
- `-Gpu` — install `onnxruntime-gpu` extra (NVIDIA CUDA) for Full profile
- `-NoCodexConfig` — skip touching `%USERPROFILE%\.codex\config.toml`
- `-DryRun` — print actions without modifying disk

---

## Option B — Windows + WSL2 Pro Setup (Best Performance on Windows)

If you run Codex CLI / builds inside **WSL2 (Ubuntu)** while using **Antigravity IDE** and **Codex Desktop** on Windows:
1. Run `.\scripts\install.ps1 -Profile lite` on Windows (wires Windows Antigravity plugin, `safety_guard.py`, and Windows Codex Desktop `1M` config).
2. Inside WSL2 Ubuntu, run `./scripts/install.sh --profile full` (runs the RAG daemon inside WSL `systemd --user` on fast ext4 NVMe + optional Linux CUDA).
3. Enable `networkingMode=mirrored` in `%USERPROFILE%\.wslconfig` so Windows Antigravity and Codex Desktop automatically reach the WSL RAG daemon at `http://127.0.0.1:8765/mcp`!
4. Run `python scripts/doctor.py` on Windows to verify everything is green.

---

## Recommended Optional CLIs (Standard Tier)

```powershell
# Fast search + Python linting + AST code graph + Secret/CI scanners
winget install BurntSushi.ripgrep.MSVC
pip install ruff graphifyy
winget install Gitleaks.Gitleaks
```

## Bootstrap Any Repository (0 Tracked Git Diff)

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\agent-os\universal-agent-os\scripts\bootstrap-project.ps1" C:\dev\my-project
```

## Uninstall

```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\agent-os\universal-agent-os\scripts\uninstall.ps1"
```
