$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot\task1-knowledge-brain"
$python = ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    python -m venv .venv
    & $python -m pip install -r requirements.txt
}
if (-not (Test-Path data\knowledge.db)) {
    Write-Host "First run: downloading and indexing. This takes hours."
    foreach ($script in "crawl_sitemap.py", "fetch_articles.py", "build_index.py", "embed.py") {
        & $python $script
    }
}

try { Invoke-RestMethod http://127.0.0.1:8000/health | Out-Null }
catch {
    Start-Process powershell -WorkingDirectory $PWD -ArgumentList "-NoExit", "-Command", "$python -m uvicorn api:app"
}
& $python -m streamlit run screen.py --browser.gatherUsageStats false
