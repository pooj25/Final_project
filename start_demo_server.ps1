$ErrorActionPreference = "Stop"
$python = "python"

if (-not (Get-Command $python -ErrorAction SilentlyContinue)) {
  $bundled = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
  if (Test-Path $bundled) {
    $python = $bundled
  }
}

& $python backend/demo_server.py
