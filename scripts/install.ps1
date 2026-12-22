<#
.SYNOPSIS
  Universal Agent OS — Windows 10/11 Native Installer (PowerShell 5.1 & 7+).
.DESCRIPTION
  Installs Universal Agent OS rules, 10 skills, PreToolUse safety hook, 1M Codex
  config + 4-tier unit-economics profiles, and optional Local Hybrid RAG MCP server
  for Google Antigravity, OpenAI Codex, and Claude Code.
  Uses NTFS Junctions so no Administrator rights or Developer Mode are required.
.EXAMPLE
  .\scripts\install.ps1 -Profile lite
  .\scripts\install.ps1 -Profile full -Targets antigravity,codex
#>
param(
  [ValidateSet("lite", "full")]
  [string]$Profile = "lite",
  [string]$Targets = "all",
  [switch]$Gpu,
  [switch]$NoCodexConfig,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RepoDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$AgentOsRoot = if ($env:AGENT_OS_ROOT) { $env:AGENT_OS_ROOT } else { Join-Path $HOME "agent-os" }
$RagDataDir = if ($env:RAG_DATA_DIR) { $env:RAG_DATA_DIR } else { Join-Path $AgentOsRoot "rag-data" }
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Has-Target([string]$Name) {
  return ($Targets -eq "all") -or (("," + $Targets.ToLower() + ",").Contains("," + $Name.ToLower() + ","))
}

function Write-Utf8NoBom([string]$Path, [string]$Content) {
  $parent = Split-Path $Path -Parent
  if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
  [System.IO.File]::WriteAllText($Path, $Content, $Utf8NoBom)
}

function Invoke-Checked([string]$Exe, [string[]]$ArgList) {
  & $Exe @ArgList
  if ($LASTEXITCODE -ne 0) {
    throw "Command failed with exit code ${LASTEXITCODE}: $Exe $($ArgList -join ' ')"
  }
}

function Find-Python {
  foreach ($cand in @("python", "python3", "py")) {
    $cmds = @(Get-Command $cand -All -ErrorAction SilentlyContinue)
    foreach ($cmd in $cmds) {
      if (-not $cmd.Source) { continue }
      try {
        $probeArgs = if ($cand -eq "py") { @("-3", "-c", "import sys; assert sys.version_info >= (3,10); print(sys.executable)") } else { @("-c", "import sys; assert sys.version_info >= (3,10); print(sys.executable)") }
        $out = @(& $cmd.Source @probeArgs 2>$null)
        $code = $LASTEXITCODE
        $resolved = if ($out.Count -gt 0) { [string]$out[0] } else { "" }
        if ($code -eq 0 -and $resolved -and (Test-Path $resolved.Trim())) {
          return $resolved.Trim()
        }
      } catch { }
    }
  }
  throw "Python 3.10+ not found on PATH. Install Python from https://python.org or 'winget install Python.Python.3.12'."
}

function Ensure-Junction([string]$LinkPath, [string]$TargetPath) {
  if ($DryRun) {
    Write-Host "  [dry-run] junction $LinkPath -> $TargetPath"
    return
  }
  if (Test-Path $LinkPath) {
    $item = Get-Item $LinkPath -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
      cmd /c rmdir "$LinkPath" | Out-Null
    } else {
      $bak = "$LinkPath.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
      Move-Item $LinkPath $bak -Force
    }
  }
  New-Item -ItemType Junction -Path $LinkPath -Target $TargetPath | Out-Null
}

function Sync-File([string]$Src, [string]$Dst, [switch]$Backup) {
  if ($DryRun) {
    Write-Host "  [dry-run] copy $Src -> $Dst"
    return
  }
  $parent = Split-Path $Dst -Parent
  if (-not (Test-Path $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
  if ($Backup -and (Test-Path $Dst)) {
    $bak = "$Dst.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    Copy-Item $Dst $bak -Force
  }
  Copy-Item $Src $Dst -Force
}

$PythonExe = Find-Python
Write-Host "=== Universal Agent OS Installer (Windows) ===" -ForegroundColor Cyan
Write-Host "  Repo:    $RepoDir"
Write-Host "  Python:  $PythonExe"
Write-Host "  Profile: $Profile | Targets: $Targets | DryRun: $DryRun"

if (-not $DryRun) {
  foreach ($d in @(
    (Join-Path $AgentOsRoot "custom-skills"),
    (Join-Path $AgentOsRoot "project-memory"),
    (Join-Path $AgentOsRoot "memory\global")
  )) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
  }
  $CanonLink = Join-Path $AgentOsRoot "universal-agent-os"
  if (($RepoDir -ne $CanonLink) -and (-not (Test-Path $CanonLink))) {
    Ensure-Junction $CanonLink $RepoDir
  }
}

$DryArgs = @()
$MergeArgs = @()
if ($DryRun) {
  $DryArgs += "--dry-run"
  $MergeArgs += "--dry-run"
}
if ($Profile -eq "full") { $MergeArgs += "--with-rag" }
$MergeScript = Join-Path $RepoDir "scripts\merge_configs.py"

# 1. Google Antigravity
if (Has-Target "antigravity") {
  Write-Host "`n--- Configuring Google Antigravity ---" -ForegroundColor Cyan
  $AgyPlugin = Join-Path $HOME ".gemini\config\plugins\universal-agent-os"
  if (-not $DryRun) {
    New-Item -ItemType Directory -Path (Join-Path $AgyPlugin "rules") -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $AgyPlugin "hooks") -Force | Out-Null
  }
  Sync-File (Join-Path $RepoDir "adapters\antigravity\plugin.json") (Join-Path $AgyPlugin "plugin.json")
  Sync-File (Join-Path $RepoDir "adapters\antigravity\rules\AGENTS.md") (Join-Path $AgyPlugin "rules\AGENTS.md")
  Sync-File (Join-Path $RepoDir "hooks\safety_guard.py") (Join-Path $AgyPlugin "hooks\safety_guard.py")
  Ensure-Junction (Join-Path $AgyPlugin "skills") (Join-Path $RepoDir "skills")

  # Write BOM-free UTF-8 hooks.json with exact resolved python.exe (works in PS 5.1 & PS 7+)
  $HooksJson = @{
    "universal-safety-guard" = @{
      enabled = $true
      PreToolUse = @(
        @{
          matcher = "run_command"
          hooks = @(
            @{
              type = "command"
              command = "`"$PythonExe`" hooks\safety_guard.py"
              timeout = 5
            }
          )
        }
      )
    }
  } | ConvertTo-Json -Depth 6
  if ($DryRun) {
    Write-Host "  [dry-run] write $(Join-Path $AgyPlugin 'hooks.json') (UTF-8 without BOM)"
  } else {
    Write-Utf8NoBom (Join-Path $AgyPlugin "hooks.json") ($HooksJson + "`n")
  }

  Invoke-Checked $PythonExe (@($MergeScript, "agy-skills", "--path", (Join-Path $HOME ".gemini\config\skills.json"), "--skill-path", (Join-Path $AgentOsRoot "custom-skills")) + $DryArgs)
  Invoke-Checked $PythonExe (@($MergeScript, "agy-mcp", "--path", (Join-Path $HOME ".gemini\antigravity\mcp_config.json")) + $MergeArgs)
}

# 2. OpenAI Codex
if (Has-Target "codex") {
  Write-Host "`n--- Configuring OpenAI Codex ---" -ForegroundColor Cyan
  $CodexDir = Join-Path $HOME ".codex"
  $AgentsSkills = Join-Path $HOME ".agents\skills"
  $CodexSkills = Join-Path $CodexDir "skills"
  if (-not $DryRun) {
    New-Item -ItemType Directory -Path $CodexSkills -Force | Out-Null
    New-Item -ItemType Directory -Path $AgentsSkills -Force | Out-Null
  }
  Sync-File (Join-Path $RepoDir "adapters\codex\AGENTS.md") (Join-Path $CodexDir "AGENTS.md") -Backup

  foreach ($root in @((Join-Path $RepoDir "skills"), (Join-Path $AgentOsRoot "custom-skills"))) {
    if (Test-Path $root) {
      Get-ChildItem $root -Directory | ForEach-Object {
        Ensure-Junction (Join-Path $AgentsSkills $_.Name) $_.FullName
        Ensure-Junction (Join-Path $CodexSkills $_.Name) $_.FullName
      }
    }
  }

  if (-not $NoCodexConfig) {
    Invoke-Checked $PythonExe (@($MergeScript, "codex", "--path", (Join-Path $CodexDir "config.toml")) + $MergeArgs)
  }
}

# 3. Anthropic Claude Code
if (Has-Target "claude") {
  Write-Host "`n--- Configuring Anthropic Claude Code ---" -ForegroundColor Cyan
  $ClaudeDir = Join-Path $HOME ".claude"
  $ClaudeSkills = Join-Path $ClaudeDir "skills"
  if (-not $DryRun) { New-Item -ItemType Directory -Path $ClaudeSkills -Force | Out-Null }
  Sync-File (Join-Path $RepoDir "adapters\claude-code\CLAUDE.md") (Join-Path $ClaudeDir "CLAUDE.md") -Backup

  foreach ($root in @((Join-Path $RepoDir "skills"), (Join-Path $AgentOsRoot "custom-skills"))) {
    if (Test-Path $root) {
      Get-ChildItem $root -Directory | ForEach-Object {
        Ensure-Junction (Join-Path $ClaudeSkills $_.Name) $_.FullName
      }
    }
  }

  Invoke-Checked $PythonExe (@($MergeScript, "claude-mcp", "--path", (Join-Path $HOME ".claude.json")) + $MergeArgs)
}

# 4. Full Profile: Local Hybrid RAG MCP Server
if ($Profile -eq "full") {
  Write-Host "`n--- Installing Local Hybrid RAG MCP Server ---" -ForegroundColor Cyan
  $RagDir = Join-Path $RepoDir "rag-server"
  $VenvPy = Join-Path $RagDir ".venv\Scripts\python.exe"
  if ($DryRun) {
    Write-Host "  [dry-run] would stop existing RAG daemon, install rag-server venv, run --index-core, and start Windows Startup launcher"
  } else {
    # Stop any existing local RAG server process BEFORE indexing to prevent Qdrant exclusive lock errors
    Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" -ErrorAction SilentlyContinue |
      Where-Object { $_.CommandLine -and $_.CommandLine -like "*server.py*--serve*" } |
      ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Milliseconds 500

    New-Item -ItemType Directory -Path (Join-Path $RagDataDir "models") -Force | Out-Null
    $ProjCfg = Join-Path $RagDataDir "projects.json"
    if (-not (Test-Path $ProjCfg)) {
      Copy-Item (Join-Path $RagDir "projects.example.json") $ProjCfg
      Write-Host "  Created template $ProjCfg (edit to index your own repos)."
    }

    $uv = Get-Command uv -ErrorAction SilentlyContinue
    if ($uv) {
      Push-Location $RagDir
      try {
        if ($Gpu) { Invoke-Checked $uv.Source @("sync", "--extra", "gpu") } else { Invoke-Checked $uv.Source @("sync") }
      } finally {
        Pop-Location
      }
    } else {
      Invoke-Checked $PythonExe @("-m", "venv", (Join-Path $RagDir ".venv"))
      Invoke-Checked $VenvPy @("-m", "pip", "install", "--upgrade", "pip")
      if ($Gpu) { Invoke-Checked $VenvPy @("-m", "pip", "install", "-e", "$RagDir[gpu]") } else { Invoke-Checked $VenvPy @("-m", "pip", "install", "-e", $RagDir) }
    }

    $env:AGENT_OS_ROOT = $AgentOsRoot
    $env:RAG_DATA_DIR = $RagDataDir
    $env:FASTEMBED_CACHE_PATH = (Join-Path $RagDataDir "models")
    $env:PYTHONUTF8 = "1"

    Write-Host "  Indexing Universal Agent OS core corpus (downloads ~320 MB ONNX models on first run)..."
    Invoke-Checked $VenvPy @("-u", (Join-Path $RagDir "server.py"), "--index-core")

    # Silent Windows Startup launcher (UTF-8 .cmd + UTF-16LE .vbs supports spaces & non-ASCII usernames)
    $StartupDir = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup"
    $CmdWrapper = Join-Path $RagDataDir "start-rag-server.cmd"
    $VbsPath = Join-Path $StartupDir "Start-Universal-Agent-RAG.vbs"
    $ServerPy = Join-Path $RagDir "server.py"
    $CmdContent = @(
      "@echo off",
      "chcp 65001 >nul",
      "set `"PYTHONUTF8=1`"",
      "set `"AGENT_OS_ROOT=$AgentOsRoot`"",
      "set `"RAG_DATA_DIR=$RagDataDir`"",
      "set `"FASTEMBED_CACHE_PATH=$RagDataDir\models`"",
      "`"$VenvPy`" -u `"$ServerPy`" --serve"
    ) -join "`r`n"
    Write-Utf8NoBom $CmdWrapper ($CmdContent + "`r`n")
    $VbsContent = "CreateObject(""WScript.Shell"").Run Chr(34) & ""$CmdWrapper"" & Chr(34), 0, False`r`n"
    [System.IO.File]::WriteAllText($VbsPath, $VbsContent, [System.Text.Encoding]::Unicode)

    # Start daemon now with properly quoted path argument
    Start-Process -FilePath $VenvPy -ArgumentList "-u", "`"$ServerPy`"", "--serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
  }
}

Write-Host "`n=== Running Doctor Check ===" -ForegroundColor Cyan
Invoke-Checked $PythonExe @((Join-Path $RepoDir "scripts\doctor.py"))
Write-Host "`nInstall complete! Restart Antigravity / Codex / Claude Code to pick up all changes." -ForegroundColor Green
