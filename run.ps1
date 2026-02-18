Write-Host "Starting system..."

$PYTHON = ".\venv\Scripts\python.exe"

if (!(Test-Path $PYTHON)) {
    Write-Host "Virtual environment not found"
    exit
}

Write-Host "Starting FastAPI..."
Start-Process -FilePath $PYTHON -ArgumentList @(
    "-m",
    "uvicorn",
    "main:app",
    "--host",
    "127.0.0.1",
    "--port",
    "8000"
)

Write-Host "Waiting for backend..."

$ready = $false
for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep 1
    try {
        Invoke-WebRequest "http://127.0.0.1:8000/health" -TimeoutSec 1 | Out-Null
        $ready = $true
        break
    } catch {}
}

if (-not $ready) {
    Write-Host "Backend failed to start"
    exit
}

Write-Host "Starting Streamlit..."
Start-Process -FilePath $PYTHON -ArgumentList @(
    "-m",
    "streamlit",
    "run",
    "app.py"
)
