$ErrorActionPreference = "Stop"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python nao encontrado no PATH."
}

Write-Host "Iniciando Sistema Financeiro em modo desenvolvimento..." -ForegroundColor Yellow
python main.py
