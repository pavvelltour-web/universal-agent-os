$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\..\scripts\rag-process.ps1')
$dir = 'C:\Demo [1]\rag-server'
$daemon = '"C:\Demo [1]\python.exe" -u "C:\Demo [1]\rag-server\server.py" --serve'
$foreign = '"C:\Python\python.exe" -u "C:\Other Project\server.py" --serve'
if (-not (Test-UniversalRagCommand $daemon $dir)) { throw 'Missed owned daemon' }
if (-not (Test-UniversalRagCommand 'python.exe -u C:\app\server.py --serve' 'C:\app')) {
  throw 'Missed unquoted path'
}
foreach ($cmd in @($foreign, $null, "$daemon --test", $daemon.Replace('--serve','--index-core'),
    $daemon.Replace(' -u ', ' other.py -u '), $daemon.Replace('[1]', '1'))) {
  if (Test-UniversalRagCommand $cmd $dir) { throw 'Matched an unrelated process' }
}
Write-Host 'Windows daemon selection checks passed.'
