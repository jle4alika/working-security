import { useQuery } from '@tanstack/react-query'

import { fetchPublicModule } from '@/entities/public-module'
import { ApiError } from '@/shared/api/client'

import { publicModuleQueryKeys } from '@/features/public-module/lib/query-keys'

export function usePublicModule(code: string | undefined) {
  return useQuery({
    queryKey: publicModuleQueryKeys.detail(code ?? ''),
    queryFn: () => fetchPublicModule(code!),
    enabled: Boolean(code),
    retry: (_, error) => !(error instanceof ApiError && error.status === 404),
  })
}