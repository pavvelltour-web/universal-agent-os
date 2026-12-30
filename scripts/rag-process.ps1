# Match the exact daemon invocation emitted by this checkout's Windows launcher.
function Test-UniversalRagCommand([string]$CommandLine, [string]$RagDir) {
  $server = [regex]::Escape((Join-Path $RagDir "server.py"))
  $python = '(?:"[^"]*\\python(?:w)?\.exe"|[^\s"]*\\python(?:w)?\.exe|python(?:w)?\.exe)'
  $scriptArg = if ($RagDir -match '\s') { '"' + $server + '"' } else { '(?:"' + $server + '"|' + $server + ')' }
  return $CommandLine -match ('^\s*' + $python + '\s+-u\s+' + $scriptArg + '\s+--serve\s*$')
}

function Stop-UniversalRag([string]$RagDir) {
  $processes = Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'pythonw.exe'"
  foreach ($process in $processes) {
    if (-not (Test-UniversalRagCommand $process.CommandLine $RagDir)) { continue }
    $current = Get-Process -Id $process.ProcessId -ErrorAction SilentlyContinue
    if (-not $current) { continue }
    # A reused PID may now refer to a different application.
    if ($current.StartTime -gt $process.CreationDate.AddMilliseconds(1)) { continue }
    Stop-Process -InputObject $current -ErrorAction Stop
    if (-not $current.WaitForExit(10000)) { throw "RAG process did not exit." }
  }
}
