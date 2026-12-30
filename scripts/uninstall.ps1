<#
.SYNOPSIS
  Cleanly uninstalls Universal Agent OS plugin/skill junctions, stops the local RAG daemon,
  and removes the Windows Startup launcher.
  Preserves ~/agent-os/project-memory, ~/agent-os/custom-skills, and *.bak-* config backups.
#>
$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RepoDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$AgentOsRoot = if ($env:AGENT_OS_ROOT) { $env:AGENT_OS_ROOT } else { Join-Path $HOME "agent-os" }
$RagDataDir = if ($env:RAG_DATA_DIR) { $env:RAG_DATA_DIR } else { Join-Path $AgentOsRoot "rag-data" }
Write-Host "=== Uninstalling Universal Agent OS (Windows) ===" -ForegroundColor Yellow

# Stop running local RAG daemon process if active
. (Join-Path $PSScriptRoot "rag-process.ps1")
Stop-UniversalRag -RagDir (Join-Path $RepoDir "rag-server")
if (Get-Command python -ErrorAction SilentlyContinue) {
  & python (Join-Path $PSScriptRoot "merge_configs.py") remove-roles --path (Join-Path $HOME ".codex\config.toml")
} else { Write-Warning "Python unavailable. Keeping Codex role files." }

$VbsPath = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\Startup\Start-Universal-Agent-RAG.vbs"
if (Test-Path $VbsPath) {
  Remove-Item $VbsPath -Force
  Write-Host "  Removed Startup launcher: $VbsPath"
}

$CmdWrapper = Join-Path $RagDataDir "start-rag-server.cmd"
if (Test-Path $CmdWrapper) {
  Remove-Item $CmdWrapper -Force
  Write-Host "  Removed Startup wrapper: $CmdWrapper"
}

$AgyPlugin = Join-Path $HOME ".gemini\config\plugins\universal-agent-os"
if (Test-Path $AgyPlugin) {
  $sk = Join-Path $AgyPlugin "skills"
  if (Test-Path $sk) { cmd /c rmdir "$sk" 2>$null | Out-Null }
  Remove-Item $AgyPlugin -Recurse -Force
  Write-Host "  Removed Antigravity plugin: $AgyPlugin"
}

Get-ChildItem (Join-Path $RepoDir "skills") -Directory | ForEach-Object {
  $name = $_.Name
  foreach ($base in @(
    (Join-Path $HOME ".agents\skills"),
    (Join-Path $HOME ".codex\skills"),
    (Join-Path $HOME ".claude\skills")
  )) {
    $target = Join-Path $base $name
    if (Test-Path $target) {
      $item = Get-Item $target -Force
      if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        cmd /c rmdir "$target" | Out-Null
      }
    }
  }
}

Write-Host "Done. Your project-memory, custom-skills, and *.bak-* backups were preserved." -ForegroundColor Green
Write-Host "Note: Restore ~/.codex/AGENTS.md or ~/.claude/CLAUDE.md from *.bak-* if you had custom routers."
