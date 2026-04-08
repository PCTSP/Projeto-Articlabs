# ETAPA 1 - Planejamento do Sistema

## 1. Visao geral

O projeto sera um sistema financeiro desktop em Python com PySide6, desenhado para uso recorrente em escritorio e administracao. A aplicacao separa de forma rigorosa o contexto financeiro da empresa e o contexto pessoal do dono, permitindo apenas integracoes rastreaveis e auditaveis.

O foco do MVP e entregar uma base robusta, visualmente profissional e operacionalmente simples, pronta para crescer sem reescrever a arquitetura.

## 2. Objetivos do produto

- Controlar receitas, despesas, contas, obrigacoes e fluxo da empresa.
- Controlar financas pessoais do dono sem misturar dados.
- Permitir visao consolidada apenas em nivel analitico e controlado.
- Registrar eventos criticos com rastreabilidade e auditoria.
- Favorecer produtividade, clareza e baixa friccao operacional.

## 3. Perfis de usuario do MVP

### 3.1 Administrador

- Configura usuarios, perfis e parametros.
- Acessa auditoria, configuracoes e relatorios completos.
- Pode aprovar e registrar movimentacoes criticas.

### 3.2 Operador financeiro

- Registra contas, receitas, despesas, categorias e movimentacoes.
- Consulta dashboards e relatorios operacionais.
- Nao gerencia configuracoes sensiveis nem usuarios.

### 3.3 Dono / Gestor

- Visualiza empresa, pessoal e consolidado simples.
- Registra pro-labore, distribuicao de lucros, aporte e retirada.
- Acompanha indicadores estrategicos e obrigacoes proximas.

## 4. Contextos financeiros do sistema

### 4.1 Contexto EMPRESA

- Caixa, contas bancarias empresariais, receitas, despesas, contas a pagar e a receber.
- Centros de classificacao e categorias empresariais.
- Fluxo de caixa, recorrencias e transferencias internas.

### 4.2 Contexto PESSOAL

- Contas pessoais, receitas pessoais, despesas pessoais e planejamento basico.
- Categorias e compromissos financeiros pessoais.

### 4.3 Integracoes controladas entre contextos

Somente os eventos abaixo podem ligar EMPRESA e PESSOAL:

- Pro-labore
- Distribuicao de lucros
- Aporte do dono na empresa
- Retirada registrada
- Transferencia rastreavel entre contextos

Cada integracao deve gerar:

- origem e destino
- usuario responsavel
- timestamp
- justificativa quando aplicavel
- reflexo contabil no contexto de origem e destino
- auditoria obrigatoria

## 5. Regras de negocio principais

- Toda movimentacao pertence a um contexto explicito: `EMPRESA` ou `PESSOAL`.
- O sistema nao permite classificar uma mesma despesa em dois contextos.
- Contas bancarias, categorias e lancamentos devem respeitar o contexto informado.
- Eventos entre empresa e dono exigem tipo de integracao valido.
- Exclusoes sensiveis devem ser logicas, preservando historico.
- Toda acao critica deve produzir log de auditoria.
- Valores monetarios devem usar tipo adequado para calculo preciso.
- O dashboard mostra consolidado apenas de forma resumida e controlada.
- Contas vencidas e a vencer devem ser destacadas com prioridade visual.

## 6. Requisitos funcionais do MVP

### 6.1 Autenticacao e acesso

- Login local com usuario e senha
- Sessao local
- Perfis de acesso
- Registro de login em auditoria

### 6.2 Dashboard

- Saldo atual empresa
- Saldo atual pessoal
- Receitas e despesas por periodo
- Contas a pagar proximas
- Contas a receber proximas
- Indicadores resumidos
- Visao consolidada simples

### 6.3 Modulo Empresa

- Contas bancarias
- Categorias empresariais
- Lancamentos financeiros
- Contas a pagar
- Contas a receber
- Fluxo de caixa
- Transferencias internas
- Recorrencias

### 6.4 Modulo Pessoal

- Contas pessoais
- Categorias pessoais
- Receitas pessoais
- Despesas pessoais
- Contas pessoais a pagar
- Planejamento financeiro basico

### 6.5 Integracao Empresa x Dono

- Pro-labore
- Distribuicao de lucros
- Aporte
- Retirada
- Transferencias rastreaveis

### 6.6 Relatorios

- Fluxo de caixa por periodo
- Receitas por categoria
- Despesas por categoria
- Contas vencidas
- Contas a vencer
- Movimentacoes por conta
- Consolidado simples

### 6.7 Auditoria

- Criacao
- Edicao
- Exclusao logica
- Login
- Eventos criticos de transferencia

## 7. Requisitos nao funcionais

- Aplicacao desktop real, sem dependencia web.
- Interface profissional, moderna e consistente.
- Arquitetura em camadas e baixo acoplamento.
- Persistencia local com SQLite.
- Preparacao para crescimento do dominio e da UI.
- Validacoes centralizadas e mensagens amigaveis.
- Logica de base64 encapsulada e substituivel por criptografia real no futuro.
- Performance adequada para uso local diario.
- Facilidade de manutencao e onboarding tecnico.

## 8. Definicao do MVP

O MVP prioriza o nucleo operacional necessario para uso real:

- Login local com perfis
- Janela principal com navegacao lateral
- Dashboard com indicadores principais
- CRUD de contas bancarias
- CRUD de categorias
- CRUD de lancamentos
- Contas a pagar e a receber
- Registro de pro-labore, distribuicao e transferencias rastreaveis
- Auditoria basica
- Relatorios essenciais
- Seed inicial com usuario administrador e dados ficticios

## 9. Escopo que fica para backlog futuro

- Multiempresa
- Conciliacao bancaria
- Anexos de comprovantes
- Exportacao para Excel e PDF
- Centro de custo
- Metas e orcamentos avancados
- Agenda financeira com alertas
- Dashboards comparativos avancados
- Criptografia real de campos sensiveis
- Backup automatico
- Sincronizacao em rede

## 10. Decisoes tecnicas de alto nivel

- Python 3.12+ para manter o projeto atualizado e tipavel.
- PySide6 para UI desktop madura e profissional.
- SQLite para simplicidade de distribuicao local.
- SQLAlchemy sera adotado nas proximas etapas para organizar entidades, repositorios e sessoes.
- Base64 sera usado apenas em campos textuais sensiveis ou configuraveis, nunca em IDs, datas ou valores monetarios.
- A arquitetura sera guiada por separacao entre UI, servicos, repositorios e persistencia.

## 11. Riscos controlados desde o inicio

- Mistura indevida entre contextos financeiros.
- Crescimento desordenado da interface.
- Regras de negocio dispersas na camada visual.
- Persistencia acoplada aos formularios.
- Uso inadequado de base64 em campos de calculo.

## 12. Criterios de aceite das etapas seguintes

- A navegacao principal deve funcionar de forma coerente entre telas.
- A estrutura visual deve parecer software corporativo real.
- O dominio deve impedir mistura entre empresa e pessoal.
- A modelagem deve estar pronta para auditoria e exclusao logica.
- O projeto deve aceitar expansao futura sem reorganizacao radical.
