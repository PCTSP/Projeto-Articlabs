# ETAPA 2 - Arquitetura, Navegacao e Padrao Visual

## 1. Principios arquiteturais

O sistema sera estruturado em camadas para separar claramente:

- interface e experiencia do usuario
- orquestracao da aplicacao
- regras de negocio
- acesso a dados
- persistencia SQLite
- utilitarios transversais

Essa separacao reduz acoplamento, facilita testes futuros e permite evolucao visual sem contaminar as regras do dominio.

## 2. Estrutura de pastas proposta

```text
Projeto Ian/
├── app/
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── ui/
│   │   ├── dialogs/
│   │   ├── layouts/
│   │   ├── theme/
│   │   ├── views/
│   │   └── widgets/
│   ├── assets/
│   └── utils/
├── docs/
└── tests/
```

## 3. Responsabilidade de cada camada

### 3.1 `app/core`

Responsavel por inicializacao, configuracao global, roteamento, controle de sessao e constantes do dominio.

Arquivos previstos:

- `config.py`
- `app_context.py`
- `router.py`
- `session.py`
- `exceptions.py`

### 3.2 `app/database`

Responsavel pela conexao com SQLite, fabrica de sessao, migracoes simples, seed e utilitarios de persistencia.

Arquivos previstos:

- `engine.py`
- `base.py`
- `session_factory.py`
- `seed.py`
- `bootstrap.py`

### 3.3 `app/models`

Responsavel pelas entidades e enumeracoes do dominio.

Arquivos previstos:

- `user.py`
- `role.py`
- `profile.py`
- `bank_account.py`
- `category.py`
- `transaction.py`
- `accounts_payable.py`
- `accounts_receivable.py`
- `transfer.py`
- `pro_labore.py`
- `profit_distribution.py`
- `recurring_entry.py`
- `audit_log.py`
- `app_setting.py`

### 3.4 `app/repositories`

Responsavel por consultas, filtros e operacoes de persistencia por agregado.

Arquivos previstos:

- `base_repository.py`
- `user_repository.py`
- `transaction_repository.py`
- `report_repository.py`
- `audit_repository.py`

### 3.5 `app/services`

Responsavel pela regra de negocio, validacoes, casos de uso e integracoes entre entidades.

Arquivos previstos:

- `auth_service.py`
- `dashboard_service.py`
- `transaction_service.py`
- `payables_service.py`
- `receivables_service.py`
- `transfer_service.py`
- `owner_integration_service.py`
- `audit_service.py`
- `report_service.py`

### 3.6 `app/ui/views`

Responsavel pelas telas principais.

Arquivos previstos:

- `login_view.py`
- `dashboard_view.py`
- `bank_accounts_view.py`
- `categories_view.py`
- `transactions_view.py`
- `accounts_payable_view.py`
- `accounts_receivable_view.py`
- `transfers_view.py`
- `pro_labore_view.py`
- `profit_distribution_view.py`
- `reports_view.py`
- `settings_view.py`
- `users_view.py`
- `audit_view.py`

### 3.7 `app/ui/widgets`

Responsavel por componentes reutilizaveis.

Arquivos previstos:

- `sidebar.py`
- `topbar.py`
- `stat_card.py`
- `data_table.py`
- `search_bar.py`
- `filter_bar.py`
- `status_badge.py`
- `toast.py`
- `section_header.py`
- `empty_state.py`
- `period_selector.py`
- `summary_strip.py`

### 3.8 `app/ui/dialogs`

Responsavel por dialogs elegantes e consistentes.

Arquivos previstos:

- `confirm_dialog.py`
- `form_dialog.py`
- `message_dialog.py`
- `credential_dialog.py`

### 3.9 `app/ui/layouts`

Responsavel por containers e composicao da janela principal.

Arquivos previstos:

- `main_window.py`
- `shell_layout.py`

### 3.10 `app/ui/theme`

Responsavel por identidade visual, tokens, QSS e icones.

Arquivos previstos:

- `palette.py`
- `metrics.py`
- `typography.py`
- `styles.qss`
- `theme_manager.py`

### 3.11 `app/utils`

Responsavel por utilitarios compartilhados e adaptadores transversais.

Arquivos previstos:

- `base64_codec.py`
- `currency.py`
- `dates.py`
- `validators.py`
- `formatters.py`
- `logging_config.py`

### 3.12 `tests`

Estrutura pronta para testes unitarios, de servico e de repositorio nas proximas etapas.

## 4. Estrategia de navegacao

### 4.1 Estrutura principal

A aplicacao tera dois estados macros:

- estado autenticado
- estado nao autenticado

Fluxo previsto:

1. Usuario abre a aplicacao
2. Sistema apresenta `LoginView`
3. Autenticacao valida credenciais e perfil
4. Sistema abre `MainWindow`
5. `MainWindow` carrega `ShellLayout` com sidebar, topbar e area central
6. A navegacao entre telas ocorre via roteador interno e `QStackedWidget`

### 4.2 Padrao de roteamento

- `Router` central gerencia rotas nomeadas
- Cada tela e registrada com chave unica
- A area central usa troca de pagina sem recriar a janela inteira
- Dialogs sao usados para criacao rapida, confirmacoes e acoes criticas

Rotas iniciais do MVP:

- `login`
- `dashboard`
- `bank_accounts`
- `categories`
- `transactions`
- `accounts_payable`
- `accounts_receivable`
- `transfers`
- `pro_labore`
- `profit_distribution`
- `reports`
- `users`
- `audit`
- `settings`

## 5. Estrategia visual da aplicacao

## 5.1 Direcao estetica

A linguagem visual seguira um padrao corporativo premium:

- base clara e sofisticada
- contraste suave
- cinzas quentes e azul profundo como cor principal
- verde para confirmacoes financeiras positivas
- amber e vermelho controlados para alertas e risco
- superficies elevadas com bordas discretas
- espacamento generoso e densidade equilibrada

## 5.2 Paleta inicial

- `primary`: azul petroleo / azul corporativo profundo
- `secondary`: cinza grafite suave
- `background`: off-white levemente frio
- `surface`: branco com sombra sutil
- `success`: verde financeiro elegante
- `warning`: dourado queimado
- `danger`: vermelho contido
- `text-primary`: grafite escuro
- `text-muted`: cinza medio

## 5.3 Tipografia

- Titulos com peso alto e espacamento controlado
- Textos operacionais com legibilidade priorizada
- Numeros financeiros com alinhamento e destaque
- Hierarquia clara entre titulo, subtitulo, rotulo, ajuda e dado

## 5.4 Layout base

- Sidebar fixa com identidade forte
- Topbar com titulo da tela, contexto e atalho de acao
- Corpo com grids e secoes bem delimitadas
- Cards de indicadores no topo das paginas analiticas
- Tabelas em containers elevados
- Formularios em secoes com ritmo visual consistente

## 5.5 Preparacao para dark theme

O MVP sera entregue em tema claro, mas a camada de tema sera tokenizada para permitir:

- troca de paleta
- reaproveitamento de QSS
- ajuste de icones e contraste

## 6. Componentes reutilizaveis planejados

### 6.1 Estruturais

- `Sidebar`
- `TopBar`
- `PageContainer`
- `SectionHeader`

### 6.2 Analiticos

- `StatCard`
- `SummaryStrip`
- `BalanceWidget`
- `ProjectionWidget`
- `PeriodSelector`

### 6.3 Operacionais

- `DataTable`
- `SearchBar`
- `FilterBar`
- `StatusBadge`
- `QuickFormPanel`

### 6.4 Feedback

- `ToastManager`
- `ConfirmDialog`
- `MessageDialog`
- `EmptyState`

## 7. Desenho das telas do MVP

## 7.1 Login

Objetivo:

- autenticar o usuario localmente

Layout:

- painel central com branding, formulario e status de sessao

Componentes:

- logo textual
- campos usuario e senha
- botao de entrar
- mensagem de erro amigavel

Validacoes:

- campos obrigatorios
- credenciais invalidas
- usuario inativo

## 7.2 Dashboard

Objetivo:

- oferecer visao rapida do estado financeiro da empresa, do pessoal e do consolidado simples

Layout:

- cards superiores
- listas laterais de contas proximas
- tabela resumida de movimentacoes recentes
- faixa de indicadores por contexto

## 7.3 Modulos operacionais

Telas:

- contas bancarias
- categorias
- lancamentos
- contas a pagar
- contas a receber
- transferencias
- pro-labore
- distribuicao de lucros

Padrao:

- barra superior com titulo e acoes
- filtros
- tabela principal
- formulario lateral ou dialog de cadastro

## 7.4 Relatorios

Objetivo:

- permitir analise por periodo, categoria, conta e status

Layout:

- filtros no topo
- cards resumidos
- tabela ou grade de resultados

## 7.5 Usuarios, configuracoes e auditoria

Objetivo:

- administracao do sistema

Padrao:

- UI mais enxuta, focada em controle e consulta

## 8. Decisoes de UX importantes

- Separacao visual explicita entre contexto empresa e pessoal.
- Cores de apoio diferentes para facilitar leitura sem poluir a interface.
- Formularios curtos para operacao diaria; formularios longos ficam em dialog ou painel dedicado.
- Acoes criticas sempre com confirmacao e texto contextual.
- Busca e filtros persistentes por tela quando fizer sentido.
- Tabelas com foco em leitura rapida, status, valor e vencimento.

## 9. Padrrao de implementacao das proximas etapas

1. Criar bootstrap da aplicacao e tema global.
2. Implementar `LoginView` e `MainWindow`.
3. Estruturar roteamento e shell principal.
4. Modelar SQLite e camada de persistencia.
5. Implementar servicos e CRUDs por prioridade operacional.
6. Conectar dashboard, relatorios e auditoria.
7. Refinar visual e documentacao final.

## 10. Decisoes justificadas

- `QStackedWidget` no shell principal simplifica a troca de telas e preserva desempenho.
- Widgets reutilizaveis evitam duplicacao visual e aceleram manutencao.
- Tema centralizado em `app/ui/theme` permite evolucao consistente do QSS.
- Repositorios e servicos separados evitam regra de negocio dentro da interface.
- Estrutura de pasta enxuta, mas com espaco claro para crescimento.
