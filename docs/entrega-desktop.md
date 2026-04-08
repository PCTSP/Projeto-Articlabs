# Entrega Desktop

## Executavel gerado

- `dist/ProjetoIan/ProjetoIan.exe`

## Como executar

1. Abra a pasta `dist/ProjetoIan`
2. Execute `ProjetoIan.exe`
3. Entre com:
   - usuario: `admin`
   - senha: `admin123`

## Como criar atalho na area de trabalho

No PowerShell, dentro da raiz do projeto:

```powershell
./create-shortcut.ps1
```

## Observacoes

- O banco SQLite sera criado e atualizado localmente na pasta `data/`
- O sistema funciona offline
- Os dados de exemplo iniciais sao criados automaticamente na primeira execucao
