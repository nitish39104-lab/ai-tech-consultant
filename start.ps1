$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$t1 = Join-Path $root "task1-knowledge-brain"
$t2 = Join-Path $root "task2-inbox-agent"
$python = Join-Path $t1 ".venv\Scripts\python.exe"

# Task 1: environment and data (first run only)
Set-Location $t1
if (-not (Test-Path $python)) {
    python -m venv .venv
    & $python -m pip install -r requirements.txt
}
if (-not (Test-Path "data\knowledge.db")) {
    Write-Host "First run: downloading and indexing the help center. This takes hours."
    foreach ($script in "crawl_sitemap.py", "fetch_articles.py", "build_index.py", "embed.py") {
        & $python $script
    }
}

# Task 2: packages (first run only)
Set-Location $t2
if (-not (Test-Path "node_modules")) { npm.cmd install }

# Start the Knowledge Brain API if it is not running
Set-Location $t1
try { Invoke-RestMethod http://127.0.0.1:8000/health | Out-Null }
catch {
    Start-Process powershell -WorkingDirectory $t1 -ArgumentList "-NoExit", "-Command", "& '$python' -m uvicorn api:app"
}

# Start the Inbox Agent screen if it is not running
if (-not (Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue)) {
    Start-Process powershell -WorkingDirectory $t2 -ArgumentList "-NoExit", "-Command", "npx.cmd tsx src/server.ts"
}

Write-Host "Inbox Agent: http://127.0.0.1:3000   API docs: http://127.0.0.1:8000/docs"
& $python -m streamlit run screen.py --browser.gatherUsageStats false
