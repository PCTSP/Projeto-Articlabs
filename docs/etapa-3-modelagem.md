# ETAPA 3 - Modelagem SQLite, Base64 e Persistencia

## 1. Estrategia de persistencia

O sistema utiliza SQLite como banco local e SQLAlchemy 2.x como camada de mapeamento. A persistencia foi estruturada para manter:

- modelos tipados
- regras de integridade explicitas
- sessao centralizada
- espaco para crescimento sem acoplamento com a interface

## 2. Estrategia de base64

Base64 sera aplicado apenas a campos textuais sensiveis ou configuraveis, por meio de um `TypeDecorator` centralizado.

### 2.1 Campos previstos com base64 neste bootstrap

- `User.full_name`
- `User.email`
- `CompanyProfile.legal_name`
- `CompanyProfile.trade_name`
- `PersonalProfile.full_name`
- `BankAccount.bank_name`
- `BankAccount.branch`
- `BankAccount.account_number`
- `Category.name`
- `Category.description`
- `Transaction.description`
- `AccountsPayable.description`
- `AccountsReceivable.description`
- `Transfer.description`
- `ProLabore.notes`
- `ProfitDistribution.notes`
- `RecurringEntry.description`
- `AuditLog.details`
- `AppSetting.value`

### 2.2 Campos que nao usam base64

- chaves primarias e estrangeiras
- datas
- datetimes
- campos booleanos
- numericos financeiros
- enums e status de sistema
- campos usados em filtro e ordenacao operacional critica

## 3. Entidades iniciais

### 3.1 `Role`

Finalidade:

- definir perfil de acesso

### 3.2 `User`

Finalidade:

- autenticar e identificar usuarios locais

### 3.3 `CompanyProfile` e `PersonalProfile`

Finalidade:

- armazenar dados base dos contextos empresarial e pessoal

### 3.4 `BankAccount` e `Category`

Finalidade:

- estruturar contas e classificacoes por contexto

### 3.5 `Transaction`, `AccountsPayable` e `AccountsReceivable`

Finalidade:

- manter o nucleo operacional financeiro

### 3.6 `Transfer`, `ProLabore` e `ProfitDistribution`

Finalidade:

- representar integracoes controladas entre empresa e dono

### 3.7 `RecurringEntry`, `AuditLog` e `AppSetting`

Finalidade:

- recorrencia, rastreabilidade e configuracao local

## 4. Regras de integridade iniciais

- `context` sempre obrigatorio para entidades financeiras
- valores monetarios usam `Numeric(14, 2)`
- exclusao logica presente onde faz sentido operacional
- timestamps padronizados por mixin
- `AuditLog` nao sofre exclusao logica

## 5. Camada de acesso a dados

Camadas implementadas nesta etapa:

- `database`: engine, base, sessao e bootstrap
- `models`: entidades ORM tipadas
- `repositories`: acesso a dados por agregado
- `services`: autenticacao, auditoria, dashboard e bootstrap operacional

## 6. Decisoes tecnicas justificadas

- Base64 foi encapsulado em um tipo customizado para futura troca por criptografia real.
- Mixins de timestamp e soft delete reduzem repeticao e mantem consistencia.
- `Numeric(14, 2)` foi adotado para calculo financeiro mais seguro.
- Modelos foram agrupados por dominio para manter o codigo legivel nesta fase inicial.
