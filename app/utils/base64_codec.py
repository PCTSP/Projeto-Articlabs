from __future__ import annotations

import base64


def encode_base64(value: str | None) -> str | None:
    if value is None:
        return None
    return base64.b64encode(value.encode("utf-8")).decode("ascii")


def decode_base64(value: str | None) -> str | None:
    if value is None:
        return None
    return base64.b64decode(value.encode("ascii")).decode("utf-8")
