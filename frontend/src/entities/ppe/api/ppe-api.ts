import type {
  EtnSearchResponse,
  OverdueReplacementsResponse,
  PpeIssue,
} from '@/entities/ppe/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'

export function fetchPpeIssues(orgId: string): Promise<PpeIssue[]> {
  return apiRequest<PpeIssue[]>(orgApiPath(orgId, 'ppe'))
}

export function createPpeIssue(
  orgId: string,
  body: { title: string; status?: string; payload?: Record<string, unknown> },
): Promise<PpeIssue> {
  return apiRequest<PpeIssue>(orgApiPath(orgId, 'ppe'), {
    method: 'POST',
    body,
  })
}

export function patchPpeIssue(
  orgId: string,
  issueId: string,
  body: {
    title?: string
    status?: string
    wear_days?: number
    size_label?: string
    issue_date?: string | null
  },
): Promise<PpeIssue> {
  return apiRequest<PpeIssue>(orgApiPath(orgId, `ppe/${issueId}`), {
    method: 'PATCH',
    body,
  })
}

export function createPpeFromRisk(
  orgId: string,
  riskCardId: string,
  body: {
    employee_id: string
    issue_date?: string | null
    wear_days?: number
    size_label?: string
    ppe_norm_code?: string | null
  },
): Promise<PpeIssue> {
  return apiRequest<PpeIssue>(orgApiPath(orgId, `ppe/from-risk/${riskCardId}`), {
    method: 'POST',
    body,
  })
}

export function downloadPpeIssueWord(orgId: string, issueId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `ppe/${issueId}/documents/word`),
    { method: 'POST' },
    `ppe-${issueId}.docx`,
  ).then(() => undefined)
}

export function downloadPpeIssueExcel(orgId: string, issueId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `ppe/${issueId}/documents/excel`),
    { method: 'POST' },
    `ppe-${issueId}.xlsx`,
  ).then(() => undefined)
}

export function searchEtn(orgId: string, q: string): Promise<EtnSearchResponse> {
  const query = encodeURIComponent(q)
  return apiRequest<EtnSearchResponse>(orgApiPath(orgId, `ppe/etn/search?q=${query}`))
}

export function fetchOverdueReplacements(orgId: string): Promise<OverdueReplacementsResponse> {
  return apiRequest<OverdueReplacementsResponse>(orgApiPath(orgId, 'ppe/overdue-replacements'))
}