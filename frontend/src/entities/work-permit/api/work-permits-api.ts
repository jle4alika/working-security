import type { PermitValidationPreview, WorkPermit } from '@/entities/work-permit/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'
import { requestAndDownloadDocument } from '@/shared/api/file-download'

export function fetchWorkPermits(orgId: string): Promise<WorkPermit[]> {
  return apiRequest<WorkPermit[]>(orgApiPath(orgId, 'work_permits'))
}

export function createWorkPermit(
  orgId: string,
  body: {
    title: string
    template_kind?: string
    valid_from?: string
    valid_until?: string
    status?: string
    payload?: Record<string, unknown>
  },
): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, 'work_permits'), {
    method: 'POST',
    body,
  })
}

export function addPermitParticipant(
  orgId: string,
  permitId: string,
  body: {
    employee_id: string
    role?: string
    training_ok?: boolean | null
    medical_ok?: boolean | null
    ppe_ok?: boolean | null
  },
): Promise<void> {
  return apiRequest(orgApiPath(orgId, `work_permits/${permitId}/participants`), {
    method: 'POST',
    body,
  }).then(() => undefined)
}

export function fetchPermitValidation(
  orgId: string,
  permitId: string,
): Promise<PermitValidationPreview> {
  return apiRequest<PermitValidationPreview>(
    orgApiPath(orgId, `work_permits/${permitId}/validation-preview`),
  )
}

export function dailyCheckPermit(orgId: string, permitId: string): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, `work_permits/${permitId}/daily-check`), {
    method: 'POST',
  })
}

export function extendPermit(orgId: string, permitId: string): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, `work_permits/${permitId}/extend`), {
    method: 'POST',
  })
}

export function issuePermit(orgId: string, permitId: string): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, `work_permits/${permitId}/issue`), {
    method: 'POST',
  })
}

export function closePermit(orgId: string, permitId: string): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, `work_permits/${permitId}/close`), {
    method: 'POST',
  })
}

export function voidPermit(orgId: string, permitId: string): Promise<WorkPermit> {
  return apiRequest<WorkPermit>(orgApiPath(orgId, `work_permits/${permitId}/void`), {
    method: 'POST',
  })
}

export function downloadPermitWord(orgId: string, permitId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `work_permits/${permitId}/documents/word`),
    { method: 'POST' },
    `permit-${permitId}.docx`,
  ).then(() => undefined)
}

export function downloadPermitExcel(orgId: string, permitId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `work_permits/${permitId}/documents/excel`),
    { method: 'POST' },
    `permit-${permitId}.xlsx`,
  ).then(() => undefined)
}