$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $root 'backend/.venv/Scripts/python.exe'
if (!(Test-Path $python)) { throw 'Run scripts/setup.ps1 first' }
Start-Process -FilePath $python -ArgumentList '-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000' -WorkingDirectory (Join-Path $root 'backend')
Start-Process -FilePath 'cmd.exe' -ArgumentList '/k','npm.cmd run dev' -WorkingDirectory (Join-Path $root 'frontend')
Write-Host 'Frontend: http://127.0.0.1:5174 | Backend: http://127.0.0.1:8000/health'
Write-Host 'Check both server windows for errors. Ollama must be running separately.'
