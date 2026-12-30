# Autonomous Agent Installation Runbook (`AGENT-INSTALL.md`)

> **Audience:** AI coding agents (**OpenAI Codex**, **Google Antigravity**, **Anthropic Claude Code**, Cursor, etc.) when a user pastes `https://github.com/pavvelltour-web/universal-agent-os` and says *"Install this"* or *"Set up this harness for me"*.

Follow these **5 deterministic steps** in order. Do not improvise manual file edits when the official installers already handle backups, NTFS junctions/symlinks, BOM-free JSON, root-level Codex 1M context, and OS background services.

---

## Step 0 — Hard Safety Rules for the Installing Agent

1. **Never overwrite configs blindly:** `scripts/install.sh` and `scripts/install.ps1` automatically create timestamped `*.bak-YYYYMMDD-HHMMSS` backups and merge non-destructively via `scripts/merge_configs.py`.
2. **Always run `--dry-run` / `-DryRun` first** before mutating user home configs.
3. **Never delete user projects, custom skills, or existing `.env` files.**
4. **Never place `model_context_window` inside `[profiles.*]`** in `~/.codex/config.toml` (it must stay at the root top-level, which `merge_configs.py` guarantees).

---

## Step 1 — Inspect the User's Machine (Read-Only)

Run ONE quick inspection command for the active OS to detect RAM, GPU, Python, `uv`, and installed harnesses:

- **macOS / Linux / WSL2:**
  ```bash
  uname -sm; python3 --version 2>/dev/null || echo "NO_PYTHON"; command -v uv git node codex claude graphify rg gitleaks || true; ls -d ~/.gemini ~/.codex ~/.claude 2>/dev/null || true; (free -h 2>/dev/null | head -n 2) || (sysctl -n hw.memsize 2>/dev/null || true); nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null || true
  ```
- **Windows (PowerShell):**
  ```powershell
  [PSCustomObject]@{
    OS = [Environment]::OSVersion.VersionString
    RAM_GB = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
    Python = (Get-Command python,py -All -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike '*\WindowsApps\*' } | Select-Object -First 1 -ExpandProperty Source)
    Tools = (@('git','uv','node','codex','claude','graphify','rg','gitleaks') | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue }) -join ','
    Harnesses = (@("$HOME\.gemini","$HOME\.codex","$HOME\.claude") | Where-Object { Test-Path $_ }) -join ','
    GPU = if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { (nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>$null) -join '; ' } else { 'none' }
  } | Format-List
  ```

---

## Step 2 — Choose Profile & Confirm Once (If User Didn't Specify)

Use this exact hardware decision rule:

| Detected Machine | Recommended Profile | Extra Flag | Background RAM |
|---|---|---|---|
| `< 16 GB RAM` OR user wants fast/minimal setup | **`lite`** | *(none)* | **0 MB** |
| `>= 16 GB RAM`, CPU-only / Apple Silicon | **`full`** | *(none)* | ~1.5–2.2 GB (RAG daemon) |
| `>= 16 GB RAM` + NVIDIA CUDA GPU (`>= 4 GB VRAM`) | **`full`** | `--gpu` / `-Gpu` | ~1.5 GB RAM + ~1 GB VRAM |

- **If the user already specified `lite` or `full` (or said "install everything"):** proceed straight to Step 3.
- **If the user only pasted the link without specifying a profile:** ask **one concise question** stating your hardware-based recommendation (e.g., *"Detected macOS 16 GB RAM + Codex & Antigravity. Install `full` (+ local Hybrid RAG MCP, ~1.5 GB RAM) or `lite` (rules + 10 skills + 1M Codex + safety guard, 0 MB RAM)?"*).

---

## Step 3 — Clone (or Update) & Dry-Run

Choose Python 3.11+ for Full and for built-in TOML support. Lite on Python 3.10 needs `tomli` for named Codex roles. If the target already contains a custom installation or a different repository, preserve it and agree a migration path with the user. Never clone over it. Check the origin and local changes before updating. Replace the profile placeholder below with the chosen value.

- **macOS / Linux / WSL2:**
  ```bash
  TARGET="${AGENT_OS_ROOT:-$HOME/agent-os}/universal-agent-os"
  if [ -d "$TARGET/.git" ]; then git -C "$TARGET" pull --ff-only; else mkdir -p "$(dirname "$TARGET")" && git clone https://github.com/pavvelltour-web/universal-agent-os.git "$TARGET"; fi
  "$TARGET/scripts/install.sh" --profile <lite|full> --dry-run
  ```
- **Windows (PowerShell):**
  ```powershell
  $root = if ($env:AGENT_OS_ROOT) { $env:AGENT_OS_ROOT } else { "$HOME\agent-os" }
  $target = Join-Path $root "universal-agent-os"
  if (Test-Path "$target\.git") { git -C $target pull --ff-only } else { New-Item -ItemType Directory -Path $root -Force | Out-Null; git clone https://github.com/pavvelltour-web/universal-agent-os.git $target }
  powershell -ExecutionPolicy Bypass -File "$target\scripts\install.ps1" -Profile <lite|full> -DryRun
  ```

Check that dry-run exits `0` before Step 4.

---

## Step 4 — Run Installer

Use `--targets antigravity,codex,claude` (Unix) or `-Targets antigravity,codex,claude` (Windows) — or omit for `all`.

- **macOS / Linux / WSL2:**
  ```bash
  "$TARGET/scripts/install.sh" --profile <lite|full>        # add --gpu on NVIDIA CUDA Linux
  ```
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File "$target\scripts\install.ps1" -Profile <lite|full>   # add -Gpu on NVIDIA CUDA
  ```

*(Windows + WSL2 pro users: run `-Profile lite` on Windows for Windows Antigravity/Codex Desktop, and `--profile full` inside WSL2 Ubuntu so both share `http://127.0.0.1:8765/mcp` over mirrored localhost.)*

---

## Step 5 — Mandatory Verification & User Handoff

1. Run the zero-dependency healthcheck:
   - Unix: `python3 "$TARGET/scripts/doctor.py"`
   - Windows: `python "$target\scripts\doctor.py"`
   - When Codex setup is enabled, check for `Codex roles: 5 unchanged`. Report skips and conflicts. Never replace edited roles without approval. Confirm available models for each profile. Configured token limits are requests, not runtime measurements.
2. If Node.js is installed, also run `node "$TARGET/scripts/validate-pack.mjs"`.
3. If `full` profile was installed, verify `http://127.0.0.1:8765/health` returns `"ok": true`.
4. Report back concisely to the user with:
   - Installed profile (`lite` or `full`), configured harnesses, and backup filenames created
   - Exact `doctor.py` summary (1M Codex context status, skill count = 10, Safety Hook status, RAG `/health` latency)
   - Clear next step: **restart Antigravity / Codex / Claude Code and open a fresh chat** so rules, hooks, 1M context, and MCP tools load cleanly
   - Optional next command to bootstrap any existing Git repo with 0 dirty files:
     - Unix: `bash ~/agent-os/universal-agent-os/scripts/bootstrap-project.sh /path/to/repo`
     - Windows: `powershell -ExecutionPolicy Bypass -File "$HOME\agent-os\universal-agent-os\scripts\bootstrap-project.ps1" C:\path\to\repo`

---

## Quick Troubleshooting for Agents

| Symptom | Cause | Exact Fix |
|---|---|---|
| `doctor.py` warns `Codex Root Context Window` or Codex shows 200k | User had `model_context_window` nested inside `[profiles.*]` or passed `--no-codex-config` / `-NoCodexConfig` | Re-run installer without `--no-codex-config` / `-NoCodexConfig`; `merge_configs.py` moves `1000000` / `900000` to root |
| Codex rejects model slug (`gpt-6.2-sol` / `gpt-6.3-astra`) | User's OpenAI plan exposes different model slugs | Inspect `~/.codex/models_cache.json` or run `codex models`, then update the root `model = "..."` key and the 4 `[profiles.*]` blocks in `~/.codex/config.toml`, then rerun setup to sync managed roles |
| WSL2 `systemd --user` not active | `systemd=true` not enabled in `/etc/wsl.conf` | Start manually (`rag-server/.venv/bin/python rag-server/server.py --serve`) or enable `[boot]\nsystemd=true` |
| User wants to index their private repos in RAG | `projects.json` starts with example placeholders | Edit `~/agent-os/rag-data/projects.json`, stop RAG daemon, run `rag-server/.venv/bin/python rag-server/server.py --index-projects` (Unix) or `rag-server\.venv\Scripts\python.exe rag-server\server.py --index-projects` (Windows), then restart daemon |
| User wants to relax prod deploy guard | `GUARD_PROD_DEPLOY = True` in `hooks/safety_guard.py` | Flip the single boolean toggle at the top of `safety_guard.py` to `False` |
