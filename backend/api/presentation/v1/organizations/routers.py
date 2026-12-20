from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from application.organizations.dto import OrganizationCardDTO
from application.organizations.requisites import organization_details_json_schema
from domains.users.infrastructure.auth import current_active_user
from domains.users.infrastructure.models import UserModel
from presentation.v1.organizations.dependencies import OrganizationServiceDep

router = APIRouter(prefix="/organizations", tags=["organizations"])


class OrganizationBody(BaseModel):
    name: str = Field(min_length=1, max_length=512)


class OrganizationDetailsPatch(BaseModel):
    """Частичное обновление реквизитов (`details`); неизвестные ключи сохраняются."""

    model_config = {"extra": "allow"}

    schema_version: str | None = None
    inn: str | None = None
    kpp: str | None = None
    ogrn: str | None = None
    legal_address: str | None = None
    actual_address: str | None = None
    phone: str | None = None
    email: str | None = None
    director_full_name: str | None = None
    director_position: str | None = None
    bank_name: str | None = None
    bank_bik: str | None = None
    checking_account: str | None = None
    correspondent_account: str | None = None


class OrganizationPatchBody(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=512)
    status: str | None = Field(default=None, pattern="^(active|archived)$")
    details: OrganizationDetailsPatch | None = None


class ActiveOrgBody(BaseModel):
    organization_id: UUID


def _list_item(org: OrganizationCardDTO) -> dict[str, Any]:
    return {
        "id": str(org.id),
        "name": org.name,
        "status": org.status,
        "details": org.details or {},
    }


def _org_json(org: OrganizationCardDTO) -> dict[str, Any]:
    body = _list_item(org)
    body["details_schema"] = organization_details_json_schema()
    return body


@router.get("")
async def list_organizations(
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    rows = await service.list_organizations(user.id)
    return [_list_item(org) for org in rows]


@router.get("/{organization_id}")
async def get_organization(
    organization_id: UUID,
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    return _org_json(await service.get_organization(user.id, organization_id))


@router.patch("/{organization_id}")
async def patch_organization(
    organization_id: UUID,
    body: OrganizationPatchBody,
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    details_patch = (
        body.details.model_dump(exclude_unset=True) if body.details is not None else None
    )
    org = await service.update_organization(
        user.id,
        organization_id,
        name=body.name,
        status=body.status,
        details_patch=details_patch,
    )
    return _org_json(org)


@router.post("", status_code=201)
async def create_organization(
    body: OrganizationBody,
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    org = await service.create_organization(user.id, body.name)
    return {"id": str(org.id), "name": org.name}


@router.post("/active")
async def set_active_organization(
    body: ActiveOrgBody,
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    organization_id = await service.set_active(user.id, body.organization_id)
    return {"organization_id": str(organization_id)}


@router.get("/active")
async def get_active_organization(
    service: OrganizationServiceDep,
    user: UserModel = Depends(current_active_user),
):
    organization_id = await service.get_active(user.id)
    return {"organization_id": str(organization_id) if organization_id else None}
