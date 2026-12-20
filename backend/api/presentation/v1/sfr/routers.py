from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from common.exceptions.errors import AppError, NotFoundError
from domains.ot.infrastructure.models import SfrExpenseTransferModel, SfrYearCaseModel
from domain.sfr.calculations import (
    CALCULATION_MODES,
    TRANSFER_MODULES,
    calculate_limit_kopecks,
    report_deadline_for_year,
    summarize_case,
)
from domains.ot.infrastructure.persistence.file_access import FileAccessService
from infrastructure.postgres.session import get_session
from presentation.v1.dependencies.module_access import require_module
from presentation.v1.dependencies.org_access import OrgAccessContext, require_org_access

router = APIRouter(tags=["sfr"])


class SfrCaseCreateBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    fiscal_year: int = Field(ge=2000, le=2100)
    calculation_mode: str = Field(default="rate_20", max_length=32)
    payroll_fund_kopecks: int = Field(default=0, ge=0)
    payload: dict = Field(default_factory=dict)


class SfrCasePatchBody(BaseModel):
    title: str | None = Field(default=None, max_length=512)
    calculation_mode: str | None = Field(default=None, max_length=32)
    payroll_fund_kopecks: int | None = Field(default=None, ge=0)
    payload: dict | None = None


class TransferBody(BaseModel):
    source_module: str = Field(max_length=32)
    source_record_id: UUID | None = None
    amount_kopecks: int = Field(gt=0)
    note: str = ""


def _case_json(row: SfrYearCaseModel, *, summary: dict | None = None) -> dict:
    data = {
        "id": str(row.id),
        "title": row.title,
        "status": row.status,
        "fiscal_year": row.fiscal_year,
        "calculation_mode": row.calculation_mode,
        "payroll_fund_kopecks": row.payroll_fund_kopecks,
        "calculated_limit_kopecks": row.calculated_limit_kopecks,
        "used_amount_kopecks": row.used_amount_kopecks,
        "report_deadline": row.report_deadline.isoformat() if row.report_deadline else None,
        "payload": row.payload,
    }
    if summary:
        data["calculation"] = summary
    return data


async def _require_case(
    session: AsyncSession,
    *,
    org_id: UUID,
    case_id: UUID,
    owner_user_id: UUID,
) -> SfrYearCaseModel:
    r = await session.execute(
        select(SfrYearCaseModel).where(
            SfrYearCaseModel.id == case_id,
            SfrYearCaseModel.organization_id == org_id,
            SfrYearCaseModel.owner_user_id == owner_user_id,
        )
    )
    row = r.scalar_one_or_none()
    if not row:
        raise NotFoundError("Кейс СФР не найден")
    return row


async def _recalc_case(session: AsyncSession, row: SfrYearCaseModel) -> dict:
    transfers = (
        await session.execute(
            select(SfrExpenseTransferModel.amount_kopecks).where(
                SfrExpenseTransferModel.case_id == row.id
            )
        )
    ).scalars()
    amounts = list(transfers)
    row.calculated_limit_kopecks = calculate_limit_kopecks(
        payroll_fund_kopecks=row.payroll_fund_kopecks,
        calculation_mode=row.calculation_mode,
    )
    row.used_amount_kopecks = sum(amounts)
    if row.fiscal_year:
        row.report_deadline = report_deadline_for_year(row.fiscal_year)
    return summarize_case(
        payroll_fund_kopecks=row.payroll_fund_kopecks,
        calculation_mode=row.calculation_mode,
        transfer_amounts=amounts,
    )


@router.post("/orgs/{org_id}/sfr", status_code=201)
async def create_sfr_case(
    org_id: UUID,
    body: SfrCaseCreateBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    if body.calculation_mode not in CALCULATION_MODES:
        raise AppError(f"Недопустимый calculation_mode: {body.calculation_mode}")
    row = SfrYearCaseModel(
        organization_id=org_id,
        owner_user_id=ctx.user_id,
        title=body.title,
        status="active",
        payload=body.payload,
        fiscal_year=body.fiscal_year,
        calculation_mode=body.calculation_mode,
        payroll_fund_kopecks=body.payroll_fund_kopecks,
        report_deadline=report_deadline_for_year(body.fiscal_year),
    )
    row.calculated_limit_kopecks = calculate_limit_kopecks(
        payroll_fund_kopecks=body.payroll_fund_kopecks,
        calculation_mode=body.calculation_mode,
    )
    summary = summarize_case(
        payroll_fund_kopecks=body.payroll_fund_kopecks,
        calculation_mode=body.calculation_mode,
        transfer_amounts=[],
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _case_json(row, summary=summary)


@router.patch("/orgs/{org_id}/sfr/{case_id}")
async def patch_sfr_case(
    org_id: UUID,
    case_id: UUID,
    body: SfrCasePatchBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    if body.calculation_mode is not None and body.calculation_mode not in CALCULATION_MODES:
        raise AppError(f"Недопустимый calculation_mode: {body.calculation_mode}")
    if body.title is not None:
        row.title = body.title
    if body.calculation_mode is not None:
        row.calculation_mode = body.calculation_mode
    if body.payroll_fund_kopecks is not None:
        row.payroll_fund_kopecks = body.payroll_fund_kopecks
    if body.payload is not None:
        row.payload = body.payload
    summary = await _recalc_case(session, row)
    await session.commit()
    await session.refresh(row)
    return _case_json(row, summary=summary)


@router.get("/orgs/{org_id}/sfr/{case_id}/calculation")
async def get_sfr_calculation(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    summary = await _recalc_case(session, row)
    await session.commit()
    await session.refresh(row)
    return summary


@router.post("/orgs/{org_id}/sfr/{case_id}/transfers", status_code=201)
async def add_sfr_transfer(
    org_id: UUID,
    case_id: UUID,
    body: TransferBody,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    if body.source_module not in TRANSFER_MODULES:
        raise AppError(f"Недопустимый source_module: {body.source_module}")
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    transfer = SfrExpenseTransferModel(
        case_id=row.id,
        source_module=body.source_module,
        source_record_id=body.source_record_id,
        amount_kopecks=body.amount_kopecks,
        note=body.note,
    )
    session.add(transfer)
    await session.flush()
    summary = await _recalc_case(session, row)
    await session.commit()
    await session.refresh(transfer)
    return {
        "id": str(transfer.id),
        "amount_kopecks": transfer.amount_kopecks,
        "calculation": summary,
    }


@router.get("/orgs/{org_id}/sfr/{case_id}/transfers")
async def list_sfr_transfers(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    r = await session.execute(
        select(SfrExpenseTransferModel).where(SfrExpenseTransferModel.case_id == case_id)
    )
    return [
        {
            "id": str(t.id),
            "source_module": t.source_module,
            "source_record_id": str(t.source_record_id) if t.source_record_id else None,
            "amount_kopecks": t.amount_kopecks,
            "note": t.note,
        }
        for t in r.scalars()
    ]


async def _transfers_for_case(session: AsyncSession, case_id: UUID) -> list[dict]:
    r = await session.execute(
        select(SfrExpenseTransferModel).where(SfrExpenseTransferModel.case_id == case_id)
    )
    return [
        {
            "source_module": t.source_module,
            "amount_kopecks": t.amount_kopecks,
            "note": t.note,
        }
        for t in r.scalars()
    ]


async def _sfr_export_context(
    session: AsyncSession, *, org_id: UUID, row: SfrYearCaseModel
) -> dict:
    summary = await _recalc_case(session, row)
    transfers = await _transfers_for_case(session, row.id)
    return {
        "title": row.title,
        "organization_id": str(org_id),
        "fiscal_year": row.fiscal_year,
        "calculation_mode": row.calculation_mode,
        "calculated_limit_kopecks": row.calculated_limit_kopecks,
        "used_amount_kopecks": row.used_amount_kopecks,
        "calculation": summary,
        "transfers": transfers,
    }


@router.post("/orgs/{org_id}/sfr/{case_id}/documents/word")
async def sfr_case_word(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    template_code = "sfr.case_word"
    context = await _sfr_export_context(session, org_id=org_id, row=row)
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }


@router.post("/orgs/{org_id}/sfr/{case_id}/documents/excel")
async def sfr_case_excel(
    org_id: UUID,
    case_id: UUID,
    session: AsyncSession = Depends(get_session),
    ctx: OrgAccessContext = Depends(require_org_access),
    _=Depends(require_module("M17")),
):
    row = await _require_case(session, org_id=org_id, case_id=case_id, owner_user_id=ctx.user_id)
    template_code = "sfr.case_xlsx"
    context = await _sfr_export_context(session, org_id=org_id, row=row)
    file_access = FileAccessService()
    file_ref = await file_access.save_rendered_document(
        session,
        template_code=template_code,
        owner_user_id=ctx.user_id,
        organization_id=org_id,
        context=context,
    )
    await session.commit()
    return {
        "template_code": template_code,
        "file_id": str(file_ref.id),
        "size_bytes": file_ref.size_bytes,
        "mime_type": file_ref.mime_type,
        "download_path": f"/api/v1/orgs/{org_id}/files/{file_ref.id}",
    }
