import type {
  CurriculumCreateBody,
  CurriculumPatchBody,
  CurriculumProgram,
  Internship,
  InternshipBody,
  ShiftReadiness,
} from '@/entities/curriculum/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchCurricula(orgId: string): Promise<CurriculumProgram[]> {
  return apiRequest<CurriculumProgram[]>(orgApiPath(orgId, 'curricula'))
}

export function createCurriculum(
  orgId: string,
  body: CurriculumCreateBody,
): Promise<CurriculumProgram> {
  return apiRequest<CurriculumProgram>(orgApiPath(orgId, 'curricula'), { method: 'POST', body })
}

export function patchCurriculum(
  orgId: string,
  programId: string,
  body: CurriculumPatchBody,
): Promise<CurriculumProgram> {
  return apiRequest<CurriculumProgram>(orgApiPath(orgId, `curricula/${programId}`), {
    method: 'PATCH',
    body,
  })
}

export function approveCurriculum(orgId: string, programId: string): Promise<CurriculumProgram> {
  return apiRequest<CurriculumProgram>(orgApiPath(orgId, `curricula/${programId}/approve`), {
    method: 'POST',
  })
}

export function fetchInternships(orgId: string): Promise<Internship[]> {
  return apiRequest<Internship[]>(orgApiPath(orgId, 'curricula/internships'))
}

export function createInternship(orgId: string, body: InternshipBody): Promise<Internship> {
  return apiRequest<Internship>(orgApiPath(orgId, 'curricula/internships'), {
    method: 'POST',
    body,
  })
}

export function fetchShiftReadiness(
  orgId: string,
  orderId: string,
  fromDate: string,
  toDate: string,
): Promise<ShiftReadiness> {
  const qs = new URLSearchParams({ from_date: fromDate, to_date: toDate })
  return apiRequest<ShiftReadiness>(
    orgApiPath(orgId, `curricula/internships/${orderId}/shift-readiness?${qs}`),
  )
}

export function downloadCurriculumProgramWord(orgId: string, programId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `curricula/${programId}/documents/word`),
    { method: 'POST' },
    `curricula-${programId}.docx`,
  ).then(() => undefined)
}

export function downloadCurriculumProgramExcel(orgId: string, programId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `curricula/${programId}/documents/excel`),
    { method: 'POST' },
    `curricula-${programId}.xlsx`,
  ).then(() => undefined)
}

export function downloadInternshipWord(orgId: string, orderId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `curricula/internships/${orderId}/documents/word`),
    { method: 'POST' },
    `internship-${orderId}.docx`,
  ).then(() => undefined)
}

export function downloadInternshipExcel(orgId: string, orderId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `curricula/internships/${orderId}/documents/excel`),
    { method: 'POST' },
    `internship-${orderId}.xlsx`,
  ).then(() => undefined)
}