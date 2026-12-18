$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Check { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
py -3.11 -m venv backend/.venv
Check
$python = Join-Path (Get-Location) 'backend/.venv/Scripts/python.exe'
& $python -m pip install -r backend/requirements.txt
Check
& $python -m pip install -r backend/requirements-ai.txt
Check
Push-Location frontend
try { npm.cmd install --no-audit --no-fund; Check; npm.cmd run build; Check } finally { Pop-Location }
& $python scripts/setup_gestures.py
Check
Write-Host 'Base dependencies installed. Install Ollama and pull qwen2.5:3b; configure Piper voice separately.'
