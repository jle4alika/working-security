import type { ModuleItem, ModuleItemCreate } from '@/shared/model/module-item'
import { apiRequest } from '@/shared/api/client'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { orgApiPath } from '@/shared/api/org-path'

export type EquipmentQrLabel = {
  token: string
  resolve_path: string
  unit_title: string
}

export type PublicEquipmentResolve = {
  unit_id: string
  public: {
    title: string
    status: string
    inventory_number?: string | null
    next_inspection_due?: string | null
  }
}

export type InspectionRecordResult = {
  unit_id: string
  inspection_count: number
  next_inspection_due: string
}

export async function fetchEquipment(orgId: string): Promise<ModuleItem[]> {
  return apiRequest<ModuleItem[]>(`/orgs/${orgId}/equipment`)
}

export async function createEquipmentUnit(
  orgId: string,
  body: ModuleItemCreate,
): Promise<ModuleItem> {
  return apiRequest<ModuleItem>(`/orgs/${orgId}/equipment`, { method: 'POST', body })
}

export async function createEquipmentQr(
  orgId: string,
  unitId: string,
): Promise<EquipmentQrLabel> {
  return apiRequest<EquipmentQrLabel>(`/orgs/${orgId}/equipment/${unitId}/qr`, {
    method: 'POST',
  })
}

export async function recordInspection(
  orgId: string,
  unitId: string,
  body: { operation?: string; result?: string; performed_at?: string | null; comment?: string },
): Promise<InspectionRecordResult> {
  return apiRequest<InspectionRecordResult>(`/orgs/${orgId}/equipment/${unitId}/inspections`, {
    method: 'POST',
    body,
  })
}

export function downloadEquipmentUnitWord(orgId: string, unitId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `equipment/${unitId}/documents/word`),
    { method: 'POST' },
    `equipment-${unitId}.docx`,
  ).then(() => undefined)
}

export function downloadEquipmentUnitExcel(orgId: string, unitId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `equipment/${unitId}/documents/excel`),
    { method: 'POST' },
    `equipment-${unitId}.xlsx`,
  ).then(() => undefined)
}

export async function fetchPublicEquipment(token: string): Promise<PublicEquipmentResolve> {
  return apiRequest<PublicEquipmentResolve>(`/public/equipment/${token}`, { skipAuth: true })
}