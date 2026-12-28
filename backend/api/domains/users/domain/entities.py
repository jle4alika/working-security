"""
Доменная сущность User — поведение и инварианты здесь.

Persistence (SQLAlchemy) и HTTP сюда не проникают: масштабирование =
добавление методов/правил в этот класс (или выделение VO позже).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar
from uuid import UUID

from domains.users.domain.errors import (
    InvalidPasswordError,
    InvalidUsernameError,
    UserInactiveError,
)

_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]+$")


@dataclass(slots=True, kw_only=True)
class User:
    """Агрегат пользователя: состояние + доменные операции."""

    MIN_PASSWORD_LENGTH: ClassVar[int] = 8
    MIN_USERNAME_LENGTH: ClassVar[int] = 3
    MAX_USERNAME_LENGTH: ClassVar[int] = 32
    COMMON_WEAK_PASSWORDS: ClassVar[frozenset[str]] = frozenset(
        {"12345678", "password", "password1", "qwerty123", "11111111"}
    )

    id: UUID
    email: str
    username: str
    hashed_password: str
    is_active: bool = True
    is_superuser: bool = False
    is_verified: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None

    # --- инварианты (можно вызвать до создания сущности) ---

    @classmethod
    def validate_password(
        cls,
        password: str,
        *,
        email: str | None = None,
        full_name: str | None = None,
    ) -> None:
        if len(password) < cls.MIN_PASSWORD_LENGTH:
            raise InvalidPasswordError(
                f"Пароль должен быть не короче {cls.MIN_PASSWORD_LENGTH} символов",
            )
        if password.isdigit():
            raise InvalidPasswordError("Пароль не должен состоять только из цифр")
        if password.lower() in cls.COMMON_WEAK_PASSWORDS:
            raise InvalidPasswordError("Слишком простой пароль")
        if email and password.lower() == email.lower().split("@")[0]:
            raise InvalidPasswordError("Пароль не должен совпадать с частью email")
        if full_name:
            tokens = [t for t in full_name.lower().split() if len(t) >= 3]
            lowered = password.lower()
            for token in tokens:
                if token in lowered or lowered in token:
                    raise InvalidPasswordError("Пароль слишком похож на ФИО")

    @classmethod
    def validate_username(cls, username: str) -> None:
        if not cls.MIN_USERNAME_LENGTH <= len(username) <= cls.MAX_USERNAME_LENGTH:
            raise InvalidUsernameError(
                f"username: длина {cls.MIN_USERNAME_LENGTH}–{cls.MAX_USERNAME_LENGTH}",
            )
        if not _USERNAME_RE.fullmatch(username):
            raise InvalidUsernameError("username: только латиница, цифры и '_'")

    @classmethod
    def normalize_username(cls, email: str, preferred: str = "") -> str:
        """Логин для регистрации: готовый preferred или нормализация / локальная часть email."""
        hint = preferred.strip()
        if hint and _USERNAME_RE.fullmatch(hint):
            cls.validate_username(hint)
            return hint

        source = hint or email.split("@", 1)[0]
        sanitized = re.sub(r"[^a-zA-Z0-9_]+", "_", source).strip("_")
        if len(sanitized) < cls.MIN_USERNAME_LENGTH:
            local = re.sub(r"[^a-zA-Z0-9_]+", "_", email.split("@", 1)[0]).strip("_")
            sanitized = f"{sanitized}_{local}".strip("_") if sanitized else local
        if len(sanitized) < cls.MIN_USERNAME_LENGTH:
            sanitized = f"{sanitized or 'u'}_usr"
        sanitized = sanitized[: cls.MAX_USERNAME_LENGTH]
        cls.validate_username(sanitized)
        return sanitized

    # --- команды ---

    def activate(self) -> None:
        self.is_active = True

    def deactivate(self) -> None:
        self.is_active = False
        self.is_superuser = False

    def mark_verified(self) -> None:
        self._ensure_active()
        self.is_verified = True

    def rename(self, username: str) -> None:
        self._ensure_active()
        self.validate_username(username)
        self.username = username

    def replace_password_hash(self, hashed_password: str) -> None:
        """Хеш считается в infra; домен только принимает готовый."""
        self._ensure_active()
        if not hashed_password:
            raise InvalidPasswordError("hashed_password пуст")
        self.hashed_password = hashed_password

    def grant_superuser(self) -> None:
        self._ensure_active()
        self.is_superuser = True

    def revoke_superuser(self) -> None:
        self.is_superuser = False

    def _ensure_active(self) -> None:
        if not self.is_active:
            raise UserInactiveError("Пользователь деактивирован")
