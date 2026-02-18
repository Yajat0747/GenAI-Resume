Write-Host "🚀 Starting Generative Resume Screening System..."

# Absolute paths (VERY IMPORTANT on Windows)
$VENV = ".\venv\Scripts"
$PYTHON = "$VENV\python.exe"

# Sanity check
if (!(Test-Path $PYTHON)) {
    Write-Host "❌ Virtual environment not found. Run: python -m venv venv"
    exit
}

# Start FastAPI backend
Start-Process powershell -ArgumentList `
"-NoExit", `
"-Command", `
"& $PYTHON -m uvicorn main:app --reload --port 8000"

# Wait to ensure backend binds to port
Start-Sleep -Seconds 4

# Start Streamlit frontend
Start-Process powershell -ArgumentList `
"-NoExit", `
"-Command", `
"& $PYTHON -m streamlit run app.py"
