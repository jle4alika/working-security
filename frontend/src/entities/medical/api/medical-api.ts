import type {
  EligibleEmployeesPreview,
  MedicalCampaign,
  MedicalCreateBody,
  MedicalPatchBody,
} from '@/entities/medical/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchMedicalCampaigns(orgId: string): Promise<MedicalCampaign[]> {
  return apiRequest<MedicalCampaign[]>(orgApiPath(orgId, 'medical'))
}

export function createMedicalCampaign(
  orgId: string,
  body: MedicalCreateBody,
): Promise<MedicalCampaign> {
  return apiRequest<MedicalCampaign>(orgApiPath(orgId, 'medical'), { method: 'POST', body })
}

export function patchMedicalCampaign(
  orgId: string,
  campaignId: string,
  body: MedicalPatchBody,
): Promise<MedicalCampaign> {
  return apiRequest<MedicalCampaign>(orgApiPath(orgId, `medical/${campaignId}`), {
    method: 'PATCH',
    body,
  })
}

export function activateMedicalCampaign(
  orgId: string,
  campaignId: string,
): Promise<MedicalCampaign> {
  return apiRequest<MedicalCampaign>(orgApiPath(orgId, `medical/${campaignId}/activate`), {
    method: 'POST',
  })
}

export function closeMedicalCampaign(orgId: string, campaignId: string): Promise<MedicalCampaign> {
  return apiRequest<MedicalCampaign>(orgApiPath(orgId, `medical/${campaignId}/close`), {
    method: 'POST',
  })
}

export function fetchEligibleEmployees(
  orgId: string,
  campaignId: string,
): Promise<EligibleEmployeesPreview> {
  return apiRequest<EligibleEmployeesPreview>(
    orgApiPath(orgId, `medical/${campaignId}/eligible-employees`),
  )
}

export function downloadMedicalCampaignWord(orgId: string, campaignId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `medical/${campaignId}/documents/word`),
    { method: 'POST' },
    `medical-${campaignId}.docx`,
  ).then(() => undefined)
}

export function downloadMedicalCampaignExcel(orgId: string, campaignId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `medical/${campaignId}/documents/excel`),
    { method: 'POST' },
    `medical-${campaignId}.xlsx`,
  ).then(() => undefined)
}