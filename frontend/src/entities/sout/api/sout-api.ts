import type {
  SoutImportCommitResult,
  SoutImportJob,
  SoutWorkplace,
} from '@/entities/sout/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'

export function fetchSoutWorkplaces(orgId: string): Promise<SoutWorkplace[]> {
  return apiRequest<SoutWorkplace[]>(orgApiPath(orgId, 'sout'))
}

export function createSoutWorkplace(
  orgId: string,
  body: {
    title: string
    status?: string
    payload?: {
      workplace_number?: string
      factor_group?: number
      assessment_class?: number
    }
  },
): Promise<SoutWorkplace> {
  return apiRequest<SoutWorkplace>(orgApiPath(orgId, 'sout'), { method: 'POST', body })
}

export function patchSoutWorkplace(
  orgId: string,
  workplaceId: string,
  body: {
    title?: string
    workplace_number?: string
    factor_group?: number | null
    assessment_class?: number | null
  },
): Promise<SoutWorkplace> {
  return apiRequest<SoutWorkplace>(orgApiPath(orgId, `sout/${workplaceId}`), {
    method: 'PATCH',
    body,
  })
}

export function createSoutImport(
  orgId: string,
  body: {
    title: string
    source_type?: string
    file_b64?: string
    use_stub_file?: boolean
  },
): Promise<SoutImportJob> {
  return apiRequest<SoutImportJob>(orgApiPath(orgId, 'sout/imports'), {
    method: 'POST',
    body,
  })
}

export function fetchSoutImport(orgId: string, jobId: string): Promise<SoutImportJob> {
  return apiRequest<SoutImportJob>(orgApiPath(orgId, `sout/imports/${jobId}`))
}

export function patchSoutImportMapping(
  orgId: string,
  jobId: string,
  column_mapping: Record<string, string>,
): Promise<SoutImportJob> {
  return apiRequest<SoutImportJob>(orgApiPath(orgId, `sout/imports/${jobId}/mapping`), {
    method: 'PATCH',
    body: { column_mapping },
  })
}

export function downloadSoutWorkplaceWord(orgId: string, workplaceId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `sout/${workplaceId}/documents/word`),
    { method: 'POST' },
    `sout-${workplaceId}.docx`,
  ).then(() => undefined)
}

export function downloadSoutWorkplaceExcel(orgId: string, workplaceId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `sout/${workplaceId}/documents/excel`),
    { method: 'POST' },
    `sout-${workplaceId}.xlsx`,
  ).then(() => undefined)
}

export function commitSoutImport(orgId: string, jobId: string): Promise<SoutImportCommitResult> {
  return apiRequest<SoutImportCommitResult>(orgApiPath(orgId, `sout/imports/${jobId}/commit`), {
    method: 'POST',
  })
}