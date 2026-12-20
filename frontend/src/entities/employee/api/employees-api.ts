import type {
  Employee,
  EmployeeBody,
  EmployeePatchBody,
  ImportJob,
  TrainingEligibility,
} from '@/entities/employee/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchEmployees(orgId: string, includeArchived = false): Promise<Employee[]> {
  const qs = includeArchived ? '?include_archived=true' : ''
  return apiRequest<Employee[]>(orgApiPath(orgId, `employees${qs}`))
}

export function createEmployee(orgId: string, body: EmployeeBody): Promise<Employee> {
  return apiRequest<Employee>(orgApiPath(orgId, 'employees'), { method: 'POST', body })
}

export function patchEmployee(
  orgId: string,
  employeeId: string,
  body: EmployeePatchBody,
): Promise<Employee> {
  return apiRequest<Employee>(orgApiPath(orgId, `employees/${employeeId}`), {
    method: 'PATCH',
    body,
  })
}

export function fetchTrainingEligibility(
  orgId: string,
  employeeId: string,
  onDate: string,
): Promise<TrainingEligibility> {
  const qs = new URLSearchParams({ on_date: onDate })
  return apiRequest<TrainingEligibility>(
    orgApiPath(orgId, `employees/${employeeId}/training-eligibility?${qs}`),
  )
}

export type OrgImportType = 'zup_employees' | 'employees_excel'

export function createOrgImport(
  orgId: string,
  importType: OrgImportType,
  body: { title: string; file_b64?: string | null },
): Promise<ImportJob> {
  return apiRequest<ImportJob>(orgApiPath(orgId, `imports/${importType}`), {
    method: 'POST',
    body,
  })
}

export function fetchOrgImportJob(orgId: string, jobId: string): Promise<ImportJob> {
  return apiRequest<ImportJob>(orgApiPath(orgId, `imports/jobs/${jobId}`))
}