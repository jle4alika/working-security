"""Политика пароля при регистрации."""

from __future__ import annotations

import pytest

from domains.users.domain.entities import User
from domains.users.domain.errors import InvalidPasswordError


def test_password_rejects_digits_only() -> None:
    with pytest.raises(InvalidPasswordError, match="цифр"):
        User.validate_password("12345678")
