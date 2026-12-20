import type {
  Department,
  DepartmentBody,
  DepartmentPatchBody,
} from '@/entities/department/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchDepartments(orgId: string): Promise<Department[]> {
  return apiRequest<Department[]>(orgApiPath(orgId, 'departments'))
}

export function createDepartment(orgId: string, body: DepartmentBody): Promise<Department> {
  return apiRequest<Department>(orgApiPath(orgId, 'departments'), { method: 'POST', body })
}

export function patchDepartment(
  orgId: string,
  departmentId: string,
  body: DepartmentPatchBody,
): Promise<Department> {
  return apiRequest<Department>(orgApiPath(orgId, `departments/${departmentId}`), {
    method: 'PATCH',
    body,
  })
}