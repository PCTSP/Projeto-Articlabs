$ErrorActionPreference = "Stop"

Write-Host "Instalando dependencias de build..." -ForegroundColor Cyan
python -m pip install -e ".[build]"

Write-Host "Gerando executavel com PyInstaller..." -ForegroundColor Cyan
python -m PyInstaller --noconfirm --clean ProjetoIan.spec

Write-Host "Build concluido. Saida em dist\\ProjetoIan" -ForegroundColor Green
