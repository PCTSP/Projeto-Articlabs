$ErrorActionPreference = "Stop"

$pythonProcesses = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -like "python*.exe" -and $_.CommandLine -match "main\.py"
}

foreach ($process in $pythonProcesses) {
    try {
        Stop-Process -Id $process.ProcessId -Force -ErrorAction Stop
    } catch {
        Write-Warning "Nao foi possivel encerrar o processo $($process.ProcessId)."
    }
}

Start-Sleep -Milliseconds 400

Write-Host "Reiniciando Sistema Financeiro em modo desenvolvimento..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot'; python main.py"
