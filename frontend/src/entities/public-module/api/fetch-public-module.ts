import type { PublicModuleDetail } from '@/entities/public-module/model/types'
import { apiRequest } from '@/shared/api/client'

export function fetchPublicModule(code: string): Promise<PublicModuleDetail> {
  return apiRequest<PublicModuleDetail>(`/public/modules/${encodeURIComponent(code)}`, {
    skipAuth: true,
  })
}