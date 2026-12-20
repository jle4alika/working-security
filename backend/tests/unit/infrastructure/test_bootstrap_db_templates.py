from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from infrastructure.document_generation.bootstrap_db_templates import (
    bootstrap_template_metadata_from_db,
)
from infrastructure.document_generation.registry import (
    file_suffix_for_template,
    mime_type_for_template,
    register_template_metadata,
)


def _engine_connect_mock(conn: AsyncMock) -> MagicMock:
    class _ConnectCtx:
        async def __aenter__(self):
            return conn

        async def __aexit__(self, *args):
            return None

    engine_mock = MagicMock()
    engine_mock.connect.return_value = _ConnectCtx()
    return engine_mock


@pytest.mark.asyncio
async def test_bootstrap_template_metadata_from_db_empty_when_no_table() -> None:
    session = AsyncMock()
    conn = AsyncMock()
    conn.run_sync = AsyncMock(return_value=False)

    with patch(
        "infrastructure.document_generation.bootstrap_db_templates.engine",
        _engine_connect_mock(conn),
    ):
        count = await bootstrap_template_metadata_from_db(session)

    assert count == 0
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_bootstrap_template_metadata_from_db_registers_codes() -> None:
    custom_code = f"custom.report_{uuid.uuid4().hex[:8]}"
    session = AsyncMock()
    result = MagicMock()
    result.all.return_value = [(custom_code, "")]
    session.execute = AsyncMock(return_value=result)

    conn = AsyncMock()
    conn.run_sync = AsyncMock(return_value=True)

    with patch(
        "infrastructure.document_generation.bootstrap_db_templates.engine",
        _engine_connect_mock(conn),
    ):
        count = await bootstrap_template_metadata_from_db(session)

    assert count == 1
    assert mime_type_for_template(custom_code) == mime_type_for_template("audit.report_word")
    assert file_suffix_for_template(custom_code) == ".bin"
    register_template_metadata(custom_code, mime_type="application/zip", suffix=".zip")
    assert file_suffix_for_template(custom_code) == ".zip"
