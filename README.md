# Sistema Financeiro

Sistema financeiro desktop em Python com PySide6 para controle financeiro empresarial e pessoal, com separação rigorosa entre contextos, integrações rastreáveis e interface voltada para uso operacional diário.

## Visão geral

O projeto foi pensado para pequena empresa e para o controle pessoal do dono, sem misturar os dois domínios.

O sistema já entrega no MVP:

- autenticação local
- dashboard analítico
- contas bancárias
- categorias
- lançamentos
- contas a pagar
- contas a receber
- transferências
- pró-labore
- distribuição de lucros
- relatórios
- auditoria
- usuários
- configurações

## Stack

- Python 3.12+
- PySide6
- SQLite
- SQLAlchemy
- QSS para tema global

## Execução

1. Crie um ambiente virtual com Python 3.12+
2. Instale as dependências:

```bash
pip install -e .
```

3. Execute:

```bash
python main.py
```

Ou no PowerShell:

```powershell
./run.ps1
```

## Desenvolvimento rápido

Durante ajustes de interface, comportamento e layout, prefira rodar a versão de desenvolvimento em vez de rebuildar o `.exe`.

Abrir o app em modo dev:

```powershell
./dev.ps1
```

Reiniciar rapidamente após mudanças:

```powershell
./quick-reload.ps1
```

## Credenciais iniciais

- usuário: `admin`
- senha: `admin123`

## Regras centrais do domínio

- separação entre contexto `EMPRESA` e `PESSOAL`
- integrações controladas apenas por transferência rastreável, pró-labore, aporte, retirada e distribuição de lucros
- auditoria de eventos críticos
- persistência local com SQLite
- uso centralizado de base64 apenas em campos textuais definidos

## Estrutura do projeto

- `app/core`: bootstrap, roteamento e contexto da aplicação
- `app/database`: SQLite, sessão e seed
- `app/models`: entidades ORM
- `app/repositories`: consultas e persistência
- `app/services`: regras de negócio
- `app/ui`: views, dialogs, widgets e tema QSS
- `app/utils`: formatação e codificação base64
- `docs`: planejamento, arquitetura e modelagem

## Build desktop

Para gerar o executável Windows com PyInstaller:

1. Instale as dependências de build:

```bash
pip install -e ".[build]"
```

2. Execute:

```powershell
./build.ps1
```

3. O resultado será gerado em:

```text
dist/ProjetoIan/
```

Arquivos relacionados:

- `ProjetoIan.spec`
- `build.ps1`
- `dev.ps1`
- `quick-reload.ps1`
- `run.ps1`
- `create-shortcut.ps1`

## Entrega

Guia rápido da versão empacotada:

- `docs/entrega-desktop.md`

## Fluxo Git

Para salvar novas mudanças no GitHub:

```powershell
git add .
git commit -m "Descreva a mudança"
git push
```
