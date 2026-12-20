import type { RiskCard } from '@/entities/risk-assessment/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'

export function fetchRiskCards(orgId: string): Promise<RiskCard[]> {
  return apiRequest<RiskCard[]>(orgApiPath(orgId, 'risk_assessment'))
}

export function createRiskCard(
  orgId: string,
  body: {
    title: string
    status?: string
    payload?: Record<string, unknown>
  },
): Promise<RiskCard> {
  return apiRequest<RiskCard>(orgApiPath(orgId, 'risk_assessment'), {
    method: 'POST',
    body,
  })
}

export function patchRiskCard(
  orgId: string,
  cardId: string,
  body: Record<string, unknown>,
): Promise<RiskCard> {
  return apiRequest<RiskCard>(orgApiPath(orgId, `risk_assessment/${cardId}`), {
    method: 'PATCH',
    body,
  })
}

export function fetchRiskScore(orgId: string, cardId: string): Promise<RiskCard> {
  return apiRequest<RiskCard>(orgApiPath(orgId, `risk_assessment/${cardId}/score`))
}

export function downloadRiskCardWord(orgId: string, cardId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `risk_assessment/${cardId}/documents/word`),
    { method: 'POST' },
    `risk-${cardId}.docx`,
  ).then(() => undefined)
}

export function downloadRiskCardExcel(orgId: string, cardId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `risk_assessment/${cardId}/documents/excel`),
    { method: 'POST' },
    `risk-${cardId}.xlsx`,
  ).then(() => undefined)
}