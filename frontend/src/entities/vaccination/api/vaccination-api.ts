import type {
  BulkVaccinationBody,
  BulkVaccinationResult,
  EmployeeVaccinationCard,
  VaccinationCalendar,
  VaccinationCreateBody,
  VaccinationEvent,
  VaccinationOverdue,
  VaccinationPatchBody,
} from '@/entities/vaccination/model/types'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchVaccinationEvents(orgId: string): Promise<VaccinationEvent[]> {
  return apiRequest<VaccinationEvent[]>(orgApiPath(orgId, 'vaccination'))
}

export function createVaccinationEvent(
  orgId: string,
  body: VaccinationCreateBody,
): Promise<VaccinationEvent> {
  return apiRequest<VaccinationEvent>(orgApiPath(orgId, 'vaccination'), { method: 'POST', body })
}

export function fetchVaccinationCalendar(orgId: string, year: number): Promise<VaccinationCalendar> {
  const qs = new URLSearchParams({ year: String(year) })
  return apiRequest<VaccinationCalendar>(orgApiPath(orgId, `vaccination/calendar?${qs}`))
}

export function fetchVaccinationOverdue(orgId: string): Promise<VaccinationOverdue> {
  return apiRequest<VaccinationOverdue>(orgApiPath(orgId, 'vaccination/overdue'))
}

export function fetchEmployeeVaccinationCard(
  orgId: string,
  employeeId: string,
): Promise<EmployeeVaccinationCard> {
  return apiRequest<EmployeeVaccinationCard>(
    orgApiPath(orgId, `vaccination/employees/${employeeId}/card`),
  )
}

export function patchVaccinationEvent(
  orgId: string,
  eventId: string,
  body: VaccinationPatchBody,
): Promise<VaccinationEvent> {
  return apiRequest<VaccinationEvent>(orgApiPath(orgId, `vaccination/${eventId}`), {
    method: 'PATCH',
    body,
  })
}

export function bulkVaccination(
  orgId: string,
  body: BulkVaccinationBody,
): Promise<BulkVaccinationResult> {
  return apiRequest<BulkVaccinationResult>(orgApiPath(orgId, 'vaccination/bulk'), {
    method: 'POST',
    body,
  })
}

export function downloadVaccinationEventWord(orgId: string, eventId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `vaccination/${eventId}/documents/word`),
    { method: 'POST' },
    `vaccination-${eventId}.docx`,
  ).then(() => undefined)
}

export function downloadVaccinationEventExcel(orgId: string, eventId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `vaccination/${eventId}/documents/excel`),
    { method: 'POST' },
    `vaccination-${eventId}.xlsx`,
  ).then(() => undefined)
}