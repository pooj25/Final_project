$ErrorActionPreference = "Stop"
$python = "python"

if (-not (Get-Command $python -ErrorAction SilentlyContinue)) {
  $bundled = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
  if (Test-Path $bundled) {
    $python = $bundled
  }
}

$port = if ($env:DEMO_PORT) { $env:DEMO_PORT } else { "8000" }
& $python -m uvicorn backend.app.main:app --host 127.0.0.1 --port $port --reload
