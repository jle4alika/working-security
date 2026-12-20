import { ApiError, expireSession, getAccessToken, messageFromFailedResponse } from '@/shared/api/client'

function resolveApiBase(): string {
  const fromEnv = import.meta.env.VITE_API_BASE
  if (typeof fromEnv === 'string' && fromEnv.trim() !== '') {
    return fromEnv.replace(/\/$/, '')
  }
  return '/api/v1'
}

function buildUrl(path: string): string {
  if (/^https?:\/\//i.test(path)) {
    return path
  }
  const base = resolveApiBase()
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  return `${base}${normalizedPath}`
}

/** Скачивание файла организации (Bearer). */
export async function downloadOrgFile(
  orgId: string,
  fileId: string,
  filename = 'document',
): Promise<void> {
  const path = `/orgs/${orgId}/files/${fileId}`
  const headers = new Headers()
  const token = getAccessToken()
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  const response = await fetch(buildUrl(path), { headers })
  if (response.status === 401) {
    expireSession()
  }
  if (!response.ok) {
    throw new ApiError(response.status, await messageFromFailedResponse(response))
  }
  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  URL.revokeObjectURL(url)
}