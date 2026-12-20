import { ApiError, apiRequest, expireSession, getAccessToken, messageFromFailedResponse } from '@/shared/api/client'

export type GeneratedDocumentResponse = {
  template_code: string
  file_id: string
  size_bytes: number
  mime_type: string
  download_path: string
}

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
  if (path.startsWith('/api/v1')) {
    return path
  }
  const base = resolveApiBase()
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  return `${base}${normalizedPath}`
}

async function fetchBlob(path: string): Promise<Blob> {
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
  return response.blob()
}

function triggerBrowserDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  URL.revokeObjectURL(url)
}

export async function downloadOrgFile(downloadPath: string, filename: string): Promise<void> {
  const blob = await fetchBlob(downloadPath)
  triggerBrowserDownload(blob, filename)
}

export async function requestAndDownloadDocument(
  path: string,
  init: { method?: string; body?: unknown },
  filename: string,
): Promise<GeneratedDocumentResponse> {
  const meta = await apiRequest<GeneratedDocumentResponse>(path, {
    method: init.method ?? 'POST',
    body: init.body,
  })
  if (!meta || typeof meta !== 'object' || !meta.download_path) {
    throw new Error('Сервер не вернул ссылку на файл.')
  }
  await downloadOrgFile(meta.download_path, filename)
  return meta
}

export async function downloadFgisXml(orgId: string): Promise<void> {
  const blob = await fetchBlob(`/orgs/${orgId}/sout/export/fgis-xml`)
  triggerBrowserDownload(blob, `sout-fgis-${orgId}.xml`)
}