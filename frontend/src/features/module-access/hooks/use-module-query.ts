import { useQuery, type UseQueryOptions } from '@tanstack/react-query'

import { ApiError } from '@/shared/api/client'

export function isModuleForbiddenError(error: unknown): boolean {
  return error instanceof ApiError && error.status === 403
}

export function moduleQueryRetry(failureCount: number, error: unknown): boolean {
  if (isModuleForbiddenError(error)) return false
  return failureCount < 2
}

export function useModuleQuery<T>(
  options: UseQueryOptions<T, Error>,
) {
  const query = useQuery({ retry: moduleQueryRetry, ...options })
  const moduleForbidden = isModuleForbiddenError(query.error)
  return { ...query, moduleForbidden }
}