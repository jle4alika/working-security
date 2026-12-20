import { ApiError } from '@/shared/api/client'

export function isModuleForbidden(error: unknown): boolean {
  return error instanceof ApiError && error.status === 403
}