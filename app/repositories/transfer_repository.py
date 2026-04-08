from __future__ import annotations

from sqlalchemy import select

from app.models.finance import ProfitDistribution, ProLabore, Transfer
from app.repositories.base_repository import BaseRepository


class TransferRepository(BaseRepository):
    def list_transfers(self) -> list[Transfer]:
        statement = select(Transfer).order_by(Transfer.transfer_date.desc(), Transfer.id.desc())
        return list(self.session.scalars(statement))

    def get_transfer_by_id(self, transfer_id: int) -> Transfer | None:
        return self.session.get(Transfer, transfer_id)

    def add_transfer(self, transfer: Transfer) -> None:
        self.session.add(transfer)

    def list_pro_labore(self) -> list[ProLabore]:
        statement = select(ProLabore).order_by(ProLabore.payment_date.desc(), ProLabore.id.desc())
        return list(self.session.scalars(statement))

    def add_pro_labore(self, entry: ProLabore) -> None:
        self.session.add(entry)

    def get_pro_labore_by_id(self, entry_id: int) -> ProLabore | None:
        return self.session.get(ProLabore, entry_id)

    def list_profit_distributions(self) -> list[ProfitDistribution]:
        statement = select(ProfitDistribution).order_by(
            ProfitDistribution.distribution_date.desc(),
            ProfitDistribution.id.desc(),
        )
        return list(self.session.scalars(statement))

    def add_profit_distribution(self, entry: ProfitDistribution) -> None:
        self.session.add(entry)

    def get_profit_distribution_by_id(self, entry_id: int) -> ProfitDistribution | None:
        return self.session.get(ProfitDistribution, entry_id)
