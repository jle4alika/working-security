from __future__ import annotations

import uuid
from pathlib import Path

from core.config import settings


class LocalFileStorage:
    def __init__(self, base_path: str | None = None) -> None:
        self._base = Path(base_path or settings.FILE_STORAGE_PATH)
        self._base.mkdir(parents=True, exist_ok=True)

    def save_bytes(self, data: bytes, suffix: str = ".bin") -> str:
        key = f"{uuid.uuid4()}{suffix}"
        path = self._base / key
        path.write_bytes(data)
        return key

    def read_bytes(self, key: str) -> bytes:
        return (self._base / key).read_bytes()
