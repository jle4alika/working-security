"""Jobs API: изоляция org/владельца при polling Celery."""

from __future__ import annotations

from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from httpx import AsyncClient

from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access


@pytest.mark.asyncio
async def test_get_job_returns_file_id_when_done(
    client: AsyncClient, app, sample_user_model
) -> None:
    org_id = uuid4()
    file_id = uuid4()
    task_id = "task-success-1"
    app.dependency_overrides[require_org_access] = lambda: OrgAccessContext(
        user_id=sample_user_model.id,
        organization_id=org_id,
    )

    mock_result = MagicMock()
    mock_result.state = "SUCCESS"
    mock_result.result = {
        "status": "done",
        "organization_id": str(org_id),
        "owner_user_id": str(sample_user_model.id),
        "file_id": str(file_id),
        "template_code": "audit.report_word",
        "size_bytes": 100,
        "mime_type": "application/zip",
    }

    import presentation.v1.jobs.routers as jobs_mod

    original = jobs_mod.AsyncResult
    jobs_mod.AsyncResult = lambda _id: mock_result  # type: ignore[assignment]
    try:
        r = await client.get(f"/api/v1/orgs/{org_id}/jobs/{task_id}")
    finally:
        jobs_mod.AsyncResult = original
        app.dependency_overrides.pop(require_org_access, None)

    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "done"
    assert body["file_id"] == str(file_id)
    assert body["download_path"].endswith(str(file_id))


@pytest.mark.asyncio
async def test_get_job_other_org_returns_404(client: AsyncClient, app, sample_user_model) -> None:
    org_id = uuid4()
    app.dependency_overrides[require_org_access] = lambda: OrgAccessContext(
        user_id=sample_user_model.id,
        organization_id=org_id,
    )

    mock_result = MagicMock()
    mock_result.state = "SUCCESS"
    mock_result.result = {
        "organization_id": str(uuid4()),
        "owner_user_id": str(sample_user_model.id),
        "file_id": str(uuid4()),
    }

    import presentation.v1.jobs.routers as jobs_mod

    original = jobs_mod.AsyncResult
    jobs_mod.AsyncResult = lambda _id: mock_result  # type: ignore[assignment]
    try:
        r = await client.get(f"/api/v1/orgs/{org_id}/jobs/other-task")
    finally:
        jobs_mod.AsyncResult = original
        app.dependency_overrides.pop(require_org_access, None)

    assert r.status_code == 404
