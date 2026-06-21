# setup_and_run.ps1
# Automated setup & demo runner for Windows PowerShell
# Usage: Open PowerShell as user, then run: .\setup_and_run.ps1

$ErrorActionPreference = "Stop"

# allow script execution for this session
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force

Write-Host "[setup] Creating virtual environment..."
python -m venv venv

Write-Host "[setup] Activating virtual environment..."
# Activate for the current session
. .\venv\Scripts\Activate.ps1

Write-Host "[setup] Upgrading pip and installing requirements..."
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host "[setup] Copying .env.example -> .env (edit .env to configure POLY_SUBGRAPH_URL / RPC / PRIVATE_KEY if needed)"
Copy-Item .env.example .env -Force

Write-Host "[setup] Creating output and models directories..."
if (-not (Test-Path -Path output)) { New-Item -ItemType Directory -Path output | Out-Null }
if (-not (Test-Path -Path models)) { New-Item -ItemType Directory -Path models | Out-Null }

Write-Host "[run] Running pipeline demo (uses sample data if POLY_SUBGRAPH_URL not set)..."
python .\scripts\run_pipeline.py --mode demo

Write-Host "[done] Demo finished. Check the 'output' and 'models' directories for results."
