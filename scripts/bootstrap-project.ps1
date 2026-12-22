<#
.SYNOPSIS
  Non-destructive project bootstrap for Windows:
  1. Adds agent patterns to .git/info/exclude (0 tracked git diff)
  2. Scaffolds 6 structured Project History Topics in ~/agent-os/project-memory/<slug>/topics/
  3. Builds free deterministic AST Graphify graph if `graphify` CLI is installed
.EXAMPLE
  .\scripts\bootstrap-project.ps1 C:\dev\my-repo my-repo
#>
param(
  [Parameter(Mandatory = $true)][string]$TargetRepo,
  [string]$Slug = ""
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$TargetAbs = (Resolve-Path $TargetRepo).Path
if (-not $Slug) {
  $Slug = ((Split-Path $TargetAbs -Leaf).ToLower() -replace '[^a-z0-9_-]+', '-').Trim('-')
}

if (Test-Path (Join-Path $TargetAbs ".git")) {
  & (Join-Path $PSScriptRoot "install-local-exclude.ps1") $TargetAbs
}

$AgentRoot = if ($env:AGENT_OS_ROOT) { $env:AGENT_OS_ROOT } else { Join-Path $HOME "agent-os" }
$TopicsDir = Join-Path $AgentRoot "project-memory\$Slug\topics"
New-Item -ItemType Directory -Path $TopicsDir -Force | Out-Null

$Templates = @{
  "00-INDEX.md" = "# $Slug — Project History Topics Index`n`n- [01-architecture-and-invariants.md](./01-architecture-and-invariants.md)`n- [02-decisions-log.md](./02-decisions-log.md)`n- [03-bugs-and-postmortems.md](./03-bugs-and-postmortems.md)`n- [04-verification-and-ci-log.md](./04-verification-and-ci-log.md)`n- [05-open-questions-and-handoffs.md](./05-open-questions-and-handoffs.md)`n"
  "01-architecture-and-invariants.md" = "# $Slug — Architecture & Non-Negotiable Invariants`n`n- Repo path: ``$TargetAbs```n- Frozen contracts & boundaries: _(document here)_`n"
  "02-decisions-log.md" = "# $Slug — Architecture & Product Decisions Log (ADRs)`n`n"
  "03-bugs-and-postmortems.md" = "# $Slug — Bugs, Root Causes & Postmortems`n`n"
  "04-verification-and-ci-log.md" = "# $Slug — Verification, Test & CI Proof Log`n`n"
  "05-open-questions-and-handoffs.md" = "# $Slug — Open Questions & Session Handoffs`n`n"
}

foreach ($kv in $Templates.GetEnumerator()) {
  $out = Join-Path $TopicsDir $kv.Key
  if (-not (Test-Path $out)) {
    Set-Content -Path $out -Value $kv.Value -Encoding UTF8
  }
}
Write-Host "OK: Project History Topics ready at $TopicsDir" -ForegroundColor Green

$g = Get-Command graphify -ErrorAction SilentlyContinue
if ($g -and -not (Test-Path (Join-Path $TargetAbs "graphify-out\graph.json"))) {
  Write-Host "Building deterministic AST graph (0 LLM tokens)..."
  Push-Location $TargetAbs
  try { & graphify update . | Out-Null } catch {}
  Pop-Location
}
