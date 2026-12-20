"""Структура реквизитов в `Organization.details` (У-1 до приложения Д)."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError, field_validator

DETAILS_SCHEMA_VERSION = "2025.1"

_INN_RE = re.compile(r"^\d{10}$|^\d{12}$")
_KPP_RE = re.compile(r"^\d{9}$")
_OGRN_RE = re.compile(r"^\d{13}$|^\d{15}$")
_BIK_RE = re.compile(r"^\d{9}$")
_ACCOUNT_RE = re.compile(r"^\d{20}$")


class OrganizationDetailsFields(BaseModel):
    """Известные поля реквизитов; дополнительные ключи разрешены (`extra=allow`)."""

    model_config = ConfigDict(extra="allow")

    schema_version: str = Field(default=DETAILS_SCHEMA_VERSION, max_length=32)
    inn: str | None = Field(default=None, max_length=12)
    kpp: str | None = Field(default=None, max_length=9)
    ogrn: str | None = Field(default=None, max_length=15)
    legal_address: str | None = Field(default=None, max_length=1024)
    actual_address: str | None = Field(default=None, max_length=1024)
    phone: str | None = Field(default=None, max_length=64)
    email: EmailStr | None = None
    director_full_name: str | None = Field(default=None, max_length=255)
    director_position: str | None = Field(default=None, max_length=255)
    bank_name: str | None = Field(default=None, max_length=255)
    bank_bik: str | None = Field(default=None, max_length=9)
    checking_account: str | None = Field(default=None, max_length=20)
    correspondent_account: str | None = Field(default=None, max_length=20)

    @field_validator("inn")
    @classmethod
    def _inn(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _INN_RE.fullmatch(value):
            raise ValueError("ИНН: 10 или 12 цифр")
        return value

    @field_validator("kpp")
    @classmethod
    def _kpp(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _KPP_RE.fullmatch(value):
            raise ValueError("КПП: 9 цифр")
        return value

    @field_validator("ogrn")
    @classmethod
    def _ogrn(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _OGRN_RE.fullmatch(value):
            raise ValueError("ОГРН: 13 или 15 цифр")
        return value

    @field_validator("bank_bik")
    @classmethod
    def _bik(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _BIK_RE.fullmatch(value):
            raise ValueError("БИК: 9 цифр")
        return value

    @field_validator("checking_account", "correspondent_account")
    @classmethod
    def _account(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _ACCOUNT_RE.fullmatch(value):
            raise ValueError("Номер счёта: 20 цифр")
        return value


def merge_organization_details(
    existing: dict[str, Any] | None, patch: dict[str, Any]
) -> dict[str, Any]:
    """Слияние PATCH `details` с проверкой известных полей."""
    base = dict(existing or {})
    base.update(patch)
    if "schema_version" not in base or not base.get("schema_version"):
        base["schema_version"] = DETAILS_SCHEMA_VERSION
    try:
        validated = OrganizationDetailsFields.model_validate(base)
    except ValidationError as exc:
        first = exc.errors()[0]
        msg = first.get("msg", "Некорректные реквизиты")
        raise ValueError(str(msg)) from exc
    return validated.model_dump(mode="json", exclude_none=False)


def organization_details_json_schema() -> dict[str, Any]:
    return OrganizationDetailsFields.model_json_schema()
