from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select

from app.core.config import AppConfig
from app.database.session_factory import create_session_factory
from app.models.finance import (
    AccountsPayable,
    AccountsReceivable,
    BankAccount,
    Category,
    ContextType,
    EntryDirection,
    Transaction,
    TransactionStatus,
)
from app.models.profile import CompanyProfile, PersonalProfile
from app.models.user import Role, User
from app.services.security_service import hash_password


def seed_initial_data(app_config: AppConfig) -> None:
    session_factory = create_session_factory(app_config)
    with session_factory() as session:
        has_admin = session.scalar(select(User).where(User.username == "admin"))
        if not has_admin:
            admin_role = Role(name="ADMIN", description="Administrador do sistema")
            operator_role = Role(name="OPERATOR", description="Operador financeiro")
            owner_role = Role(name="OWNER", description="Dono / gestor")
            session.add_all([admin_role, operator_role, owner_role])
            session.flush()

            session.add(
                User(
                    username="admin",
                    password_hash=hash_password("admin123"),
                    full_name="Administrador Local",
                    email="admin@projetoian.local",
                    role_id=admin_role.id,
                    is_active=True,
                )
            )

            session.add(
                CompanyProfile(
                    legal_name="Ian Consultoria Financeira Ltda",
                    trade_name="Ian Financeiro",
                    document_number="00.000.000/0001-00",
                )
            )
            session.add(
                PersonalProfile(
                    full_name="Ian Proprietario",
                    document_number="000.000.000-00",
                )
            )

            session.add_all(
                [
                    BankAccount(
                        context=ContextType.COMPANY,
                        name="Conta Empresarial Principal",
                        bank_name="Banco Central Empresarial",
                        branch="0001",
                        account_number="12345-6",
                        account_type="CORRENTE",
                        current_balance=Decimal("12500.00"),
                    ),
                    BankAccount(
                        context=ContextType.PERSONAL,
                        name="Conta Pessoal",
                        bank_name="Banco Pessoal",
                        branch="0001",
                        account_number="98765-4",
                        account_type="CORRENTE",
                        current_balance=Decimal("4200.00"),
                    ),
                    Category(
                        context=ContextType.COMPANY,
                        direction=EntryDirection.INCOME,
                        name="Receita de Servicos",
                        description="Entradas de servicos prestados",
                        color_tag="#2C8C68",
                    ),
                    Category(
                        context=ContextType.COMPANY,
                        direction=EntryDirection.EXPENSE,
                        name="Despesas Operacionais",
                        description="Custos fixos e operacionais",
                        color_tag="#C76B50",
                    ),
                    Category(
                        context=ContextType.PERSONAL,
                        direction=EntryDirection.EXPENSE,
                        name="Moradia",
                        description="Gastos residenciais e contas fixas",
                        color_tag="#7A6FF0",
                    ),
                ]
            )

            session.flush()
        _seed_operational_samples(session)
        session.commit()


def _seed_operational_samples(session) -> None:
    has_transactions = session.scalar(
        select(func.count(Transaction.id)).where(Transaction.deleted_at.is_(None))
    )
    if has_transactions:
        return

    company_account = session.scalar(
        select(BankAccount).where(BankAccount.context == ContextType.COMPANY).order_by(BankAccount.id.asc())
    )
    personal_account = session.scalar(
        select(BankAccount).where(BankAccount.context == ContextType.PERSONAL).order_by(BankAccount.id.asc())
    )
    company_income = session.scalar(
        select(Category).where(
            Category.context == ContextType.COMPANY,
            Category.direction == EntryDirection.INCOME,
        )
    )
    company_expense = session.scalar(
        select(Category).where(
            Category.context == ContextType.COMPANY,
            Category.direction == EntryDirection.EXPENSE,
        )
    )

    if company_account and company_income and company_expense:
        session.add_all(
            [
                Transaction(
                    context=ContextType.COMPANY,
                    direction=EntryDirection.INCOME,
                    status=TransactionStatus.RECEIVED,
                    description="Recebimento de contrato mensal",
                    amount=Decimal("8500.00"),
                    transaction_date=date.today() - timedelta(days=2),
                    due_date=date.today() - timedelta(days=2),
                    bank_account_id=company_account.id,
                    category_id=company_income.id,
                    created_by_id=1,
                ),
                Transaction(
                    context=ContextType.COMPANY,
                    direction=EntryDirection.EXPENSE,
                    status=TransactionStatus.PAID,
                    description="Pagamento de fornecedores",
                    amount=Decimal("2100.00"),
                    transaction_date=date.today() - timedelta(days=1),
                    due_date=date.today() - timedelta(days=1),
                    bank_account_id=company_account.id,
                    category_id=company_expense.id,
                    created_by_id=1,
                ),
            ]
        )

        session.add_all(
            [
                AccountsPayable(
                    context=ContextType.COMPANY,
                    description="Aluguel do escritorio",
                    amount=Decimal("1850.00"),
                    due_date=date.today() + timedelta(days=3),
                    status="OPEN",
                    bank_account_id=company_account.id,
                    category_id=company_expense.id,
                ),
                AccountsReceivable(
                    context=ContextType.COMPANY,
                    description="Parcela de servicos recorrentes",
                    amount=Decimal("4200.00"),
                    due_date=date.today() + timedelta(days=5),
                    status="OPEN",
                    bank_account_id=company_account.id,
                    category_id=company_income.id,
                ),
            ]
        )

    if personal_account:
        personal_category = session.scalar(
            select(Category).where(
                Category.context == ContextType.PERSONAL,
                Category.direction == EntryDirection.EXPENSE,
            )
        )
        if personal_category:
            session.add(
                Transaction(
                    context=ContextType.PERSONAL,
                    direction=EntryDirection.EXPENSE,
                    status=TransactionStatus.PAID,
                    description="Despesa residencial",
                    amount=Decimal("680.00"),
                    transaction_date=date.today() - timedelta(days=3),
                    due_date=date.today() - timedelta(days=3),
                    bank_account_id=personal_account.id,
                    category_id=personal_category.id,
                    created_by_id=1,
                )
            )
