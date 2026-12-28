import type {
  IncidentAttachment,
  IncidentCase,
  IncidentStage,
  IncidentsAnalytics,
} from '@/entities/incident/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'
import { requestAndDownloadDocument } from '@/shared/api/file-download'

export function fetchIncidents(orgId: string): Promise<IncidentCase[]> {
  return apiRequest<IncidentCase[]>(orgApiPath(orgId, 'incidents'))
}

export function createIncident(
  orgId: string,
  body: {
    title: string
    case_kind: string
    severity: string
    incident_date?: string
    status?: string
    payload?: Record<string, unknown>
  },
): Promise<IncidentCase> {
  return apiRequest<IncidentCase>(orgApiPath(orgId, 'incidents'), {
    method: 'POST',
    body,
  })
}

export function patchIncident(
  orgId: string,
  caseId: string,
  body: Record<string, unknown>,
): Promise<IncidentCase> {
  return apiRequest<IncidentCase>(orgApiPath(orgId, `incidents/${caseId}`), {
    method: 'PATCH',
    body,
  })
}

export function fetchIncidentStages(orgId: string, caseId: string): Promise<IncidentStage[]> {
  return apiRequest<IncidentStage[]>(orgApiPath(orgId, `incidents/${caseId}/stages`))
}

export function completeIncidentStage(orgId: string, caseId: string, stageId: string): Promise<void> {
  return apiRequest(orgApiPath(orgId, `incidents/${caseId}/stages/${stageId}/complete`), {
    method: 'POST',
    body: {},
  }).then(() => undefined)
}

export function extendIncidentInvestigation(orgId: string, caseId: string): Promise<IncidentCase> {
  return apiRequest<IncidentCase>(orgApiPath(orgId, `incidents/${caseId}/extend-investigation`), {
    method: 'POST',
  })
}

export function fetchIncidentsAnalytics(orgId: string): Promise<IncidentsAnalytics> {
  return apiRequest<IncidentsAnalytics>(orgApiPath(orgId, 'incidents/analytics/summary'))
}

export function downloadIncidentWord(orgId: string, caseId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `incidents/${caseId}/documents/word`),
    { method: 'POST' },
    `incident-${caseId}.docx`,
  ).then(() => undefined)
}

export function downloadIncidentExcel(orgId: string, caseId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `incidents/${caseId}/documents/excel`),
    { method: 'POST' },
    `incident-${caseId}.xlsx`,
  ).then(() => undefined)
}

export function fetchIncidentAttachments(
  orgId: string,
  caseId: string,
): Promise<IncidentAttachment[]> {
  return apiRequest<IncidentAttachment[]>(orgApiPath(orgId, `incidents/${caseId}/attachments`))
}

export function uploadIncidentAttachment(
  orgId: string,
  caseId: string,
  file: File,
  caption?: string,
): Promise<{ download_path: string }> {
  const body = new FormData()
  body.append('file', file)
  if (caption?.trim()) body.append('caption', caption.trim())
  return apiRequest<{ download_path: string }>(
    orgApiPath(orgId, `incidents/${caseId}/attachments/upload`),
    { method: 'POST', body },
  )
}