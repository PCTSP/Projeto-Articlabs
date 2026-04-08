# Projeto Ian

Sistema financeiro desktop em Python com PySide6 para controle financeiro empresarial e pessoal, com separacao rigorosa entre contextos e integracoes rastreaveis.

## Status atual

Implementadas as etapas iniciais:

- planejamento do produto
- arquitetura e navegacao
- modelagem inicial com SQLite + SQLAlchemy
- bootstrap da aplicacao
- login local
- janela principal com sidebar e dashboard inicial
- CRUD de contas bancarias, categorias e lancamentos
- contas a pagar e contas a receber
- transferencias, pro-labore e distribuicao de lucros
- auditoria e relatorios
- usuarios e configuracoes locais

## Execucao

1. Crie um ambiente virtual com Python 3.12+
2. Instale as dependencias:

```bash
pip install -e .
```

3. Execute:

```bash
python main.py
```

Ou, no PowerShell:

```powershell
./run.ps1
```

Para ajustes rapidos de interface e comportamento durante o desenvolvimento, prefira:

```powershell
./dev.ps1
```

E, para fechar a instancia Python atual e reabrir o app rapidamente sem rebuildar o `.exe`:

```powershell
./quick-reload.ps1
```

## Credenciais iniciais

- usuario: `admin`
- senha: `admin123`

## Recursos do MVP

- Separacao entre contexto `EMPRESA` e `PESSOAL`
- Integracoes controladas apenas por transferencia rastreavel, pro-labore, aporte, retirada e distribuicao de lucros
- Dashboard com indicadores, vencimentos proximos e movimentacoes recentes
- Auditoria de logins e eventos criticos
- Relatorios consolidados por contexto
- Persistencia local em SQLite
- Base64 centralizado em campos textuais sensiveis ou configuraveis

## Estrutura tecnica

- `app/core`: bootstrap, roteamento e contexto da aplicacao
- `app/database`: SQLite, sessao e seed
- `app/models`: entidades ORM
- `app/repositories`: consultas e persistencia
- `app/services`: regras de negocio
- `app/ui`: views, dialogs, widgets e tema QSS
- `app/utils`: formatacao e codificacao base64

## Observacoes de armazenamento

- Base64 e usado apenas em campos textuais definidos na modelagem
- IDs, datas e valores monetarios nao usam base64
- valores financeiros usam `Numeric(14, 2)` para calculo consistente

## Build desktop

Para gerar um executavel Windows com PyInstaller:

1. Instale as dependencias de build:

```bash
pip install -e ".[build]"
```

2. Execute o script:

```powershell
./build.ps1
```

3. O resultado sera gerado em `dist/ProjetoIan/`

Arquivos relacionados ao build:

- `ProjetoIan.spec`
- `build.ps1`
- `dev.ps1`
- `quick-reload.ps1`
- `run.ps1`
- `create-shortcut.ps1`

## Entrega

Guia rapido de uso da versao empacotada:

- `docs/entrega-desktop.md`
