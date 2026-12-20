import type {
  AdminAuditLogResponse,
  AdminLeadsResponse,
  ChecklistCreateBody,
  ChecklistImportResult,
  ChecklistItem,
  LeadStatus,
  ReferenceEdition,
  ReferenceImportApplyResult,
  ReferenceImportJob,
  ReferenceImportValidateResult,
  RiskLevelsResponse,
  SfrActivity,
  SfrActivityPatch,
} from '@/entities/admin/model/types'
import { apiRequest } from '@/shared/api/client'

export type AuditLogQuery = {
  limit?: number
  offset?: number
  actor_user_id?: string
  action?: string
}

export function fetchAdminAuditLog(query: AuditLogQuery = {}): Promise<AdminAuditLogResponse> {
  const params = new URLSearchParams()
  if (query.limit != null) params.set('limit', String(query.limit))
  if (query.offset != null) params.set('offset', String(query.offset))
  if (query.actor_user_id?.trim()) params.set('actor_user_id', query.actor_user_id.trim())
  if (query.action?.trim()) params.set('action', query.action.trim())
  const qs = params.toString()
  return apiRequest<AdminAuditLogResponse>(`/admin/audit-log${qs ? `?${qs}` : ''}`)
}

export function fetchAdminLeads(): Promise<AdminLeadsResponse> {
  return apiRequest<AdminLeadsResponse>('/admin/leads')
}

export function patchConnectionLead(leadId: string, status: LeadStatus): Promise<{ id: string; status: string }> {
  return apiRequest(`/admin/leads/connection/${leadId}`, {
    method: 'PATCH',
    body: { status },
  })
}

export function patchSpecialTariffLead(
  leadId: string,
  status: LeadStatus,
): Promise<{ id: string; status: string }> {
  return apiRequest(`/admin/leads/special-tariff/${leadId}`, {
    method: 'PATCH',
    body: { status },
  })
}

export type ChecklistQuery = {
  edition_id?: string
  industry_block?: string
}

export function patchChecklistItem(
  itemId: string,
  body: { text?: string; industry_block?: string; penalties?: Record<string, number> },
): Promise<ChecklistItem> {
  return apiRequest<ChecklistItem>(`/admin/audit-checklist/${itemId}`, {
    method: 'PATCH',
    body,
  })
}

export function createChecklistItem(body: ChecklistCreateBody): Promise<ChecklistItem> {
  return apiRequest<ChecklistItem>('/admin/audit-checklist', {
    method: 'POST',
    body,
  })
}

export function deleteChecklistItem(itemId: string): Promise<{ deleted: boolean; id: string }> {
  return apiRequest<{ deleted: boolean; id: string }>(`/admin/audit-checklist/${itemId}`, {
    method: 'DELETE',
  })
}

export function importChecklistFile(
  file: File,
  defaultEditionId?: string,
): Promise<ChecklistImportResult> {
  const body = new FormData()
  body.append('file', file)
  if (defaultEditionId?.trim()) body.append('default_edition_id', defaultEditionId.trim())
  return apiRequest<ChecklistImportResult>('/admin/audit-checklist/import/file', {
    method: 'POST',
    body,
  })
}

export function fetchAdminChecklist(query: ChecklistQuery = {}): Promise<ChecklistItem[]> {
  const params = new URLSearchParams()
  if (query.edition_id?.trim()) params.set('edition_id', query.edition_id.trim())
  if (query.industry_block?.trim()) params.set('industry_block', query.industry_block.trim())
  const qs = params.toString()
  return apiRequest<ChecklistItem[]>(`/admin/audit-checklist${qs ? `?${qs}` : ''}`)
}

export function fetchReferenceEditions(): Promise<ReferenceEdition[]> {
  return apiRequest<ReferenceEdition[]>('/admin/reference-editions')
}

export function fetchSfrActivities(): Promise<SfrActivity[]> {
  return apiRequest<SfrActivity[]>('/admin/sfr/activities')
}

export function createSfrActivity(body: {
  code: string
  title: string
  norm_ref?: string
  is_active?: boolean
}): Promise<SfrActivity> {
  return apiRequest<SfrActivity>('/admin/sfr/activities', {
    method: 'POST',
    body,
  })
}

export function patchSfrActivity(activityId: string, body: SfrActivityPatch): Promise<SfrActivity> {
  return apiRequest<SfrActivity>(`/admin/sfr/activities/${activityId}`, {
    method: 'PATCH',
    body,
  })
}

export function deleteSfrActivity(activityId: string): Promise<{ deleted: boolean; id: string }> {
  return apiRequest<{ deleted: boolean; id: string }>(`/admin/sfr/activities/${activityId}`, {
    method: 'DELETE',
  })
}

function referenceImportForm(
  file: File,
  editionCode?: string,
  editionVersion?: string,
  dryRun?: boolean,
): FormData {
  const body = new FormData()
  body.append('file', file)
  if (editionCode?.trim()) body.append('edition_code', editionCode.trim())
  if (editionVersion?.trim()) body.append('edition_version', editionVersion.trim())
  if (dryRun != null) body.append('dry_run', dryRun ? 'true' : 'false')
  return body
}

export function validateReferenceImport(
  kind: string,
  file: File,
  editionCode?: string,
  editionVersion?: string,
): Promise<ReferenceImportValidateResult> {
  return apiRequest<ReferenceImportValidateResult>(`/admin/reference-imports/${kind}/validate`, {
    method: 'POST',
    body: referenceImportForm(file, editionCode, editionVersion),
  })
}

export function applyReferenceImport(
  kind: string,
  file: File,
  editionCode?: string,
  editionVersion?: string,
  dryRun = false,
): Promise<ReferenceImportApplyResult | ReferenceImportValidateResult> {
  return apiRequest<ReferenceImportApplyResult | ReferenceImportValidateResult>(
    `/admin/reference-imports/${kind}/apply`,
    {
      method: 'POST',
      body: referenceImportForm(file, editionCode, editionVersion, dryRun),
    },
  )
}

export function fetchReferenceImportJob(jobId: string): Promise<ReferenceImportJob> {
  return apiRequest<ReferenceImportJob>(`/admin/reference-imports/jobs/${jobId}`)
}

export function fetchRiskLevels(): Promise<RiskLevelsResponse> {
  return apiRequest<RiskLevelsResponse>('/admin/risk-levels')
}

export function patchRiskLevels(
  levels: RiskLevelsResponse['levels'],
): Promise<{ levels: RiskLevelsResponse['levels'] }> {
  return apiRequest<{ levels: RiskLevelsResponse['levels'] }>('/admin/risk-levels', {
    method: 'PATCH',
    body: { levels },
  })
}