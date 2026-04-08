$ErrorActionPreference = "Stop"

$desktop = [Environment]::GetFolderPath("Desktop")
$target = Join-Path $PSScriptRoot "dist\ProjetoIan\ProjetoIan.exe"
$shortcutPath = Join-Path $desktop "Projeto Ian.lnk"

if (-not (Test-Path $target)) {
    throw "Executavel nao encontrado em $target. Gere o build antes de criar o atalho."
}

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $target
$shortcut.WorkingDirectory = Split-Path $target
$shortcut.IconLocation = $target
$shortcut.Save()

Write-Host "Atalho criado em: $shortcutPath" -ForegroundColor Green
