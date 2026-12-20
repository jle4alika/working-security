"""API М01: sync, чек-лист, пункты, фото, Word, share."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from httpx import AsyncClient

from domains.ot.infrastructure.persistence.module_access import ModuleAccessService
from domains.ot.infrastructure.models import (
    AuditChecklistItemModel,
    AuditInspectionModel,
    AuditItemResultModel,
    PublicShareTokenModel,
)
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access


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
def org_ctx(sample_user_model) -> OrgAccessContext:
    return OrgAccessContext(user_id=sample_user_model.id, organization_id=uuid4())


@pytest.fixture
def audit_setup(app, org_ctx, sample_user_model, monkeypatch):
    audit_id = uuid4()
    audit = AuditInspectionModel(
        id=audit_id,
        organization_id=org_ctx.organization_id,
        owner_user_id=sample_user_model.id,
        title="Проверка",
        status="active",
        payload={"penalties": {"dl": 100}, "inspection_date": "2026-01-15"},
    )
    audit.updated_at = datetime(2026, 1, 1)

    checklist = AuditChecklistItemModel(
        id=uuid4(),
        text="Пожарный выход",
        industry_block="общее",
        penalties={"dl": 50},
    )
    item_result = AuditItemResultModel(
        id=uuid4(),
        inspection_id=audit_id,
        checklist_item_id=checklist.id,
        answer="нет",
        legal_basis="ст. 1",
        penalties={"dl": 50},
        photo_file_ids=[],
    )
    item_result.updated_at = datetime(2026, 1, 1, 12, 0, 0)

    share_token_holder: dict[str, PublicShareTokenModel] = {}
    item_store: dict[str, AuditItemResultModel] = {str(item_result.id): item_result}

    session = MagicMock()
    session.add = MagicMock(
        side_effect=lambda obj: (
            share_token_holder.update({"token": obj})
            if isinstance(obj, PublicShareTokenModel)
            else None
        )
    )
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()

    async def execute(stmt):
        stmt_str = str(stmt)
        if "public_share_tokens" in stmt_str:
            return _ExecuteResult(scalar=share_token_holder.get("token"))
        if "violation_remediation_plans" in stmt_str:
            return _ExecuteResult(scalar=None)
        if "audit_checklist_items" in stmt_str:
            if "WHERE" in stmt_str.upper() and str(checklist.id) in stmt_str:
                return _ExecuteResult(scalars=[checklist])
            return _ExecuteResult(scalars=[checklist])
        if "audit_item_results" in stmt_str:
            if str(item_result.id) in stmt_str:
                return _ExecuteResult(scalar=item_result)
            return _ExecuteResult(scalars=[item_result])
        if "audit_inspections" in stmt_str:
            return _ExecuteResult(scalar=audit)
        if "violation_remediation_plans" in stmt_str:
            return _ExecuteResult(scalar=None)
        return _ExecuteResult()

    session.execute = AsyncMock(side_effect=execute)

    async def _session_dep():
        yield session

    app.dependency_overrides[require_org_access] = lambda: org_ctx
    app.dependency_overrides[get_session] = _session_dep
    monkeypatch.setattr(ModuleAccessService, "ensure_module", AsyncMock(return_value=None))

    yield {
        "org_id": org_ctx.organization_id,
        "audit_id": audit_id,
        "audit": audit,
        "checklist": checklist,
        "item_result": item_result,
        "session": session,
        "item_store": item_store,
    }

    app.dependency_overrides.pop(get_session, None)
    app.dependency_overrides.pop(require_org_access, None)


@pytest.mark.asyncio
async def test_audit_share_and_public_report(client: AsyncClient, audit_setup) -> None:
    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    r = await client.post(f"/api/v1/orgs/{org_id}/audits/{audit_id}/share")
    assert r.status_code == 200
    body = r.json()
    assert "public_url" in body
    assert body.get("expires_at")
    token = body["public_url"].rsplit("/", 1)[-1]
    pub = await client.get(f"/api/v1/public/audit-reports/{token}")
    assert pub.status_code == 200
    data = pub.json()
    assert data["audit"]["title"] == "Проверка"
    assert "payload" not in data["audit"]
    assert "items" in data["audit"]


@pytest.mark.asyncio
async def test_audit_word_returns_file_metadata(
    client: AsyncClient, audit_setup, monkeypatch
) -> None:
    from domains.ot.infrastructure.persistence import file_access as fa_mod

    mock_ref = MagicMock()
    mock_ref.id = uuid4()
    mock_ref.size_bytes = 123
    mock_ref.mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    captured: dict = {}

    async def _save_rendered(*_a, **kwargs):
        captured.update(kwargs)
        return mock_ref

    monkeypatch.setattr(fa_mod.FileAccessService, "save_rendered_document", _save_rendered)

    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    r = await client.post(f"/api/v1/orgs/{org_id}/audits/{audit_id}/documents/word")
    assert r.status_code == 200
    data = r.json()
    assert data["async"] is False
    assert data["file_id"] == str(mock_ref.id)
    assert "download_path" in data
    assert captured.get("template_code") == "audit.report_word"
    context = captured.get("context") or {}
    assert context.get("penalties", {}).get("dl") == 100
    assert context.get("items")
    assert context["items"][0].get("text") == "Пожарный выход"


@pytest.mark.asyncio
async def test_specialist_can_list_checklist(client: AsyncClient, audit_setup) -> None:
    org_id = audit_setup["org_id"]
    r = await client.get(f"/api/v1/orgs/{org_id}/audits/checklist")
    assert r.status_code == 200
    rows = r.json()
    assert len(rows) == 1
    assert rows[0]["text"] == "Пожарный выход"


@pytest.mark.asyncio
async def test_list_item_results(client: AsyncClient, audit_setup) -> None:
    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    r = await client.get(f"/api/v1/orgs/{org_id}/audits/{audit_id}/items")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1
    assert items[0]["answer"] == "нет"
    assert items[0]["checklist_text"] == "Пожарный выход"


@pytest.mark.asyncio
async def test_get_audit_by_id(app, org_ctx, sample_user_model, client, monkeypatch) -> None:
    audit_id = uuid4()
    audit = AuditInspectionModel(
        id=audit_id,
        organization_id=org_ctx.organization_id,
        owner_user_id=sample_user_model.id,
        title="Карточка",
        status="active",
        payload={},
    )
    session = MagicMock()

    async def execute(stmt):
        if "audit_inspections" in str(stmt):
            return _ExecuteResult(scalar=audit)
        return _ExecuteResult()

    session.execute = AsyncMock(side_effect=execute)

    async def _session_dep():
        yield session

    app.dependency_overrides[require_org_access] = lambda: org_ctx
    app.dependency_overrides[get_session] = _session_dep
    monkeypatch.setattr(ModuleAccessService, "ensure_module", AsyncMock(return_value=None))

    r = await client.get(f"/api/v1/orgs/{org_ctx.organization_id}/audit/{audit_id}")
    assert r.status_code == 200
    assert r.json()["title"] == "Карточка"

    app.dependency_overrides.pop(get_session, None)
    app.dependency_overrides.pop(require_org_access, None)


@pytest.mark.asyncio
async def test_audit_sync_conflict_skipped_without_client_timestamp(
    app, client: AsyncClient, org_ctx, sample_user_model, monkeypatch
) -> None:
    import presentation.v1.audit.routers as audit_routers

    async def _fake_sync(*_a, **_k):
        return {
            "synced": [],
            "skipped": [{"client_id": "x", "reason": "conflict_server_kept"}],
            "synced_count": 0,
        }

    session = MagicMock()
    session.commit = AsyncMock()
    session.execute = AsyncMock(return_value=_ExecuteResult())

    async def _session_dep():
        yield session

    app.dependency_overrides[require_org_access] = lambda: org_ctx
    app.dependency_overrides[get_session] = _session_dep
    monkeypatch.setattr(ModuleAccessService, "ensure_module", AsyncMock(return_value=None))
    monkeypatch.setattr(audit_routers, "sync_audit_batch", _fake_sync)

    r = await client.post(
        f"/api/v1/orgs/{org_ctx.organization_id}/audits/sync",
        json={"items": [{"client_id": "x", "title": "t"}]},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["synced_count"] == 0
    assert body["skipped"][0]["reason"] == "conflict_server_kept"

    app.dependency_overrides.pop(get_session, None)
    app.dependency_overrides.pop(require_org_access, None)


@pytest.mark.asyncio
async def test_photo_rejects_oversized_file(client: AsyncClient, audit_setup, monkeypatch) -> None:
    from core import config as config_mod

    monkeypatch.setattr(config_mod.settings, "AUDIT_MAX_PHOTO_BYTES", 10)
    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    files = {"file": ("big.jpg", BytesIO(b"x" * 20), "image/jpeg")}
    r = await client.post(
        f"/api/v1/orgs/{org_id}/audits/{audit_id}/photos",
        files=files,
    )
    assert r.status_code == 400
    assert audit_setup["session"].add.call_count == 0


@pytest.mark.asyncio
async def test_photo_unknown_item_result_404(client: AsyncClient, audit_setup) -> None:
    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    files = {"file": ("a.jpg", BytesIO(b"abc"), "image/jpeg")}
    data = {"item_result_id": str(uuid4())}

    async def execute(stmt):
        stmt_str = str(stmt)
        if "audit_inspections" in stmt_str:
            return _ExecuteResult(scalar=audit_setup["audit"])
        if "audit_item_results" in stmt_str:
            return _ExecuteResult(scalar=None)
        return _ExecuteResult()

    audit_setup["session"].execute = AsyncMock(side_effect=execute)

    r = await client.post(
        f"/api/v1/orgs/{org_id}/audits/{audit_id}/photos",
        files=files,
        data=data,
    )
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_remediation_plan_put_and_get(client: AsyncClient, audit_setup) -> None:
    org_id = audit_setup["org_id"]
    audit_id = audit_setup["audit_id"]
    put = await client.put(
        f"/api/v1/orgs/{org_id}/audits/{audit_id}/remediation-plan",
        json={"status": "draft", "payload": {"items": [{"title": "Устранить"}]}},
    )
    assert put.status_code == 200
    get = await client.get(f"/api/v1/orgs/{org_id}/audits/{audit_id}/remediation-plan")
    assert get.status_code == 200
