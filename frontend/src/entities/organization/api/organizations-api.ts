import type {
  ActiveOrgResponse,
  Organization,
  OrganizationDetails,
} from '@/entities/organization/model/types'
import { apiRequest } from '@/shared/api/client'

export function fetchOrganizations(): Promise<Organization[]> {
  return apiRequest<Organization[]>('/organizations')
}

export function createOrganization(name: string): Promise<Pick<Organization, 'id' | 'name'>> {
  return apiRequest<Pick<Organization, 'id' | 'name'>>('/organizations', {
    method: 'POST',
    body: { name },
  })
}

export function fetchActiveOrganization(): Promise<ActiveOrgResponse> {
  return apiRequest<ActiveOrgResponse>('/organizations/active')
}

export function setActiveOrganization(organizationId: string): Promise<ActiveOrgResponse> {
  return apiRequest<ActiveOrgResponse>('/organizations/active', {
    method: 'POST',
    body: { organization_id: organizationId },
  })
}

export function fetchOrganization(organizationId: string): Promise<Organization> {
  return apiRequest<Organization>(`/organizations/${organizationId}`)
}

export function patchOrganization(
  organizationId: string,
  body: { name?: string; details?: OrganizationDetails },
): Promise<Organization> {
  return apiRequest<Organization>(`/organizations/${organizationId}`, {
    method: 'PATCH',
    body,
  })
}