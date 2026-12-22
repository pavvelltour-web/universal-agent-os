<#
.SYNOPSIS
  Adds local agent file patterns to a Git repo's .git/info/exclude (never touches tracked .gitignore).
.EXAMPLE
  .\scripts\install-local-exclude.ps1 C:\dev\my-repo
#>
param(
  [Parameter(Mandatory = $true, ValueFromRemainingArguments = $true)]
  [string[]]$RepoPaths
)

$ErrorActionPreference = "Stop"
$Patterns = @(
  "AGENTS.md",
  "CLAUDE.md",
  "GEMINI.md",
  ".agents/",
  ".agent/",
  ".claude/",
  ".cursor/",
  "rules/",
  "graphify-out/",
  ".DS_Store"
)

foreach ($repo in $RepoPaths) {
  $excludeFile = Join-Path $repo ".git\info\exclude"
  if (-not (Test-Path $excludeFile)) {
    throw "Not a Git repository root (missing $excludeFile): $repo"
  }
  $existing = @(Get-Content $excludeFile -ErrorAction SilentlyContinue)
  $added = 0
  foreach ($pat in $Patterns) {
    if ($existing -notcontains $pat) {
      Add-Content -Path $excludeFile -Value $pat -Encoding UTF8
      $added++
    }
  }
  Write-Host "OK: $repo (.git/info/exclude updated, added=$added patterns)" -ForegroundColor Green
}
