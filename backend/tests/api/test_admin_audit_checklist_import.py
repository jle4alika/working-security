"""Admin: импорт и фильтры справочника чек-листа (приложение А)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from httpx import AsyncClient

from domains.ot.infrastructure.models import AuditChecklistItemModel, ReferenceEditionModel
from infrastructure.postgres.session import get_session


class _Scalars:
    def __init__(self, items: list) -> None:
        self._items = items

    def all(self) -> list:
        return self._items


class _ExecuteResult:
    def __init__(self, scalar=None, scalars: list | None = None) -> None:
        self._scalar = scalar
        self._scalars = scalars or []

    def scalar_one_or_none(self):
        return self._scalar

    def scalars(self) -> _Scalars:
        return _Scalars(self._scalars)


@pytest.fixture
def admin_user(sample_user_model):
    sample_user_model.is_superuser = True
    return sample_user_model


@pytest.fixture
def admin_session_override(app, admin_user):
    edition_id = uuid4()
    edition = ReferenceEditionModel(
        id=edition_id,
        code="app_a",
        version="2025.1",
        source_uri="seed://test",
    )
    stored_items: list[AuditChecklistItemModel] = []

    session = MagicMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock(side_effect=lambda obj: stored_items.append(obj))

    async def execute(stmt):
        stmt_str = str(stmt)
        if "reference_editions" in stmt_str:
            if "WHERE" in stmt_str.upper():
                if str(edition_id) in stmt_str:
                    return _ExecuteResult(scalar=edition_id)
                return _ExecuteResult(scalars=[edition])
            return _ExecuteResult(scalars=[edition])
        if "audit_checklist_items" in stmt_str:
            return _ExecuteResult(scalars=stored_items)
        if "audit_log" in stmt_str:
            return _ExecuteResult()
        return _ExecuteResult()

    session.execute = AsyncMock(side_effect=execute)

    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override
    yield session, edition_id, stored_items
    app.dependency_overrides.pop(get_session, None)


@pytest.mark.asyncio
async def test_non_admin_forbidden(client: AsyncClient, app, sample_user_model) -> None:
    from unittest.mock import AsyncMock, MagicMock

    from infrastructure.postgres.session import get_session

    sample_user_model.is_superuser = False
    session = AsyncMock()
    no_profile = MagicMock()
    no_profile.scalar_one_or_none.return_value = None
    session.execute = AsyncMock(return_value=no_profile)

    async def _override():
        yield session

    app.dependency_overrides[get_session] = _override
    try:
        response = await client.get("/api/v1/admin/audit-checklist")
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_json_import_validates_edition(client: AsyncClient, admin_session_override) -> None:
    _session, edition_id, _stored = admin_session_override
    bad = uuid4()
    response = await client.post(
        "/api/v1/admin/audit-checklist/import",
        json={
            "items": [
                {"text": "ok", "edition_id": str(edition_id)},
                {"text": "bad", "edition_id": str(bad)},
            ]
        },
    )
    assert response.status_code == 400
    assert "errors" in response.json()
    assert not [x for x in _stored if isinstance(x, AuditChecklistItemModel)]


@pytest.mark.asyncio
async def test_json_import_success(client: AsyncClient, admin_session_override) -> None:
    _session, edition_id, stored = admin_session_override
    response = await client.post(
        "/api/v1/admin/audit-checklist/import",
        json={
            "items": [
                {"text": "Пункт 1", "edition_id": str(edition_id), "industry_block": "office"}
            ]
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["imported_count"] == 1
    assert len([x for x in stored if isinstance(x, AuditChecklistItemModel)]) == 1


@pytest.mark.asyncio
async def test_file_import_csv(client: AsyncClient, admin_session_override) -> None:
    _session, edition_id, stored = admin_session_override
    csv_content = f"text,industry_block,edition_id\nP1,general,{edition_id}\n"
    response = await client.post(
        "/api/v1/admin/audit-checklist/import/file",
        files={"file": ("checklist.csv", csv_content.encode(), "text/csv")},
    )
    assert response.status_code == 201
    assert response.json()["imported_count"] == 1
    assert len([x for x in stored if isinstance(x, AuditChecklistItemModel)]) == 1


@pytest.mark.asyncio
async def test_list_reference_editions(client: AsyncClient, admin_session_override) -> None:
    response = await client.get("/api/v1/admin/reference-editions")
    assert response.status_code == 200
    data = response.json()
    assert data[0]["code"] == "app_a"
