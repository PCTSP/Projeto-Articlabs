from __future__ import annotations

from sqlalchemy import String, TypeDecorator

from app.utils.base64_codec import decode_base64, encode_base64


class EncodedString(TypeDecorator[str]):
    impl = String
    cache_ok = True

    def __init__(self, length: int) -> None:
        super().__init__(length=length)

    def process_bind_param(self, value: str | None, dialect) -> str | None:
        return encode_base64(value)

    def process_result_value(self, value: str | None, dialect) -> str | None:
        return decode_base64(value)
