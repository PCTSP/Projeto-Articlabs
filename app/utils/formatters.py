from __future__ import annotations

from decimal import Decimal


def format_currency_brl(value: Decimal) -> str:
    text = f"{value:,.2f}"
    return f"R$ {text}".replace(",", "X").replace(".", ",").replace("X", ".")
