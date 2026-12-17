
Write-Host "Starting ClickHouse in WSL2..." -ForegroundColor Cyan
wsl -u root service clickhouse-server start

# Keep WSL2 awake
Start-Process -WindowStyle Hidden -FilePath "wsl" -ArgumentList "sleep", "infinity"

Start-Sleep -Seconds 2

$ping = wsl curl -s http://127.0.0.1:8123/ping

if ($ping -eq "Ok.") {
    Write-Host "ClickHouse is healthy." -ForegroundColor Green
}
else {
    Write-Host "ClickHouse is not responding." -ForegroundColor Red
    exit 1
}

Write-Host "Checking Ollama..." -ForegroundColor Cyan

try {
    $null = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
    Write-Host "Ollama is running." -ForegroundColor Green
}
catch {
    Write-Host "Ollama is not reachable. Start it before using AI queries." -ForegroundColor Yellow
}

# Start FastAPI using project virtual environment
Write-Host "Starting FastAPI..." -ForegroundColor Cyan

$pythonPath = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

Start-Process -FilePath $pythonPath `
    -ArgumentList "-m uvicorn api:app --host 127.0.0.1 --port 8000 --reload" `
    -WorkingDirectory $PSScriptRoot

# Wait until FastAPI and ClickHouse are healthy
Write-Host "Waiting for API and ClickHouse..." -ForegroundColor Cyan

$apiReady = $false

for ($i = 1; $i -le 30; $i++) {
    try {
        $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 3

        if ($response.status -eq "healthy") {
            $apiReady = $true
            break
        }
    }
    catch {
        Start-Sleep -Seconds 2
    }
}

if (-not $apiReady) {
    Write-Host "FastAPI or ClickHouse failed health checks." -ForegroundColor Red
    exit 1
}

Write-Host "FastAPI and ClickHouse are ready!" -ForegroundColor Green

# Open dashboard only after backend is ready
Write-Host "Opening PulseBI dashboard..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:8000/dashboard"
