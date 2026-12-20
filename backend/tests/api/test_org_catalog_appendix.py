"""Организации (реквизиты), публичный каталог, демо-пак приложения Д."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient

from domains.ot.infrastructure.models import (
    DocumentTemplateModel,
    LegalDocumentVersionModel,
    OrganizationModel,
    ReferenceEditionModel,
)
from infrastructure.postgres.session import get_session


def _scalar_result(value):
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _rows_result(items):
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


@pytest.mark.asyncio
async def test_public_module_unknown_returns_404(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_scalar_result(None))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/modules/M99")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_public_legal_documents_list(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    doc = LegalDocumentVersionModel(slug="policy", version="1.0", url="/legal/policy")
    session = AsyncMock()
    session.execute = AsyncMock(return_value=_rows_result([doc]))

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/legal-documents")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    body = response.json()
    assert body[0]["slug"] == "policy"
    assert body[0]["version"] == "1.0"


@pytest.mark.asyncio
async def test_public_document_forms_catalog(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    edition = ReferenceEditionModel(code="app_b", version="2025.1")
    tpl = DocumentTemplateModel(
        module_code="M01",
        template_code="audit.report_word",
        edition_id=edition.id,
        title="Отчёт",
        storage_key="templates/app_b/M01_audit_report.docx",
    )
    row = MagicMock()
    row.all.return_value = [(tpl, edition)]
    session = AsyncMock()
    session.execute = AsyncMock(return_value=row)

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.get("/api/v1/public/document-forms")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 200
    item = response.json()[0]
    assert item["module_code"] == "M01"
    assert item["edition"]["code"] == "app_b"


@pytest.mark.asyncio
async def test_patch_organization_details_merges_and_validates(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    org_id = uuid4()
    org = OrganizationModel(
        id=org_id,
        owner_user_id=sample_user_model.id,
        name="Демо",
        status="active",
        details={"inn": "7700000000"},
    )
    session = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock(side_effect=[_scalar_result(org), _scalar_result(org)])

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        bad = await client.patch(
            f"/api/v1/organizations/{org_id}",
            json={"details": {"inn": "12"}},
        )
        assert bad.status_code == 400
        ok = await client.patch(
            f"/api/v1/organizations/{org_id}",
            json={"details": {"kpp": "770701001", "legal_address": "Москва"}},
        )
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert ok.status_code == 200
    assert org.details["inn"] == "7700000000"
    assert org.details["kpp"] == "770701001"
    assert "details_schema" in ok.json()


@pytest.mark.asyncio
async def test_admin_import_demo_pack_app_d(
    client: AsyncClient, app: FastAPI, sample_user_model
) -> None:
    sample_user_model.is_superuser = True
    session = AsyncMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()

    edition = ReferenceEditionModel(code="app_d", version="demo-2025.1")
    session.execute = AsyncMock(
        side_effect=[
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
            _scalar_result(None),
        ]
    )

    async def _session_override():
        yield session

    app.dependency_overrides[get_session] = _session_override
    try:
        response = await client.post("/api/v1/admin/demo-pack/app-d/import")
    finally:
        app.dependency_overrides.pop(get_session, None)

    assert response.status_code == 201
    data = response.json()
    assert data["pack"] == "app_d"
    assert data["legal_documents"] >= 1
