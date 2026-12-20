import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/api/org-path'

export type DocumentJobStatus = {
  status: string
  task_id: string
  file_id?: string | null
  download_path?: string | null
  error?: string
  mime_type?: string
  size_bytes?: number
  template_code?: string
}

export async function getDocumentJob(orgId: string, taskId: string): Promise<DocumentJobStatus> {
  return apiRequest<DocumentJobStatus>(orgApiPath(orgId, `jobs/${taskId}`))
}

const PENDING = new Set(['pending'])

export async function pollDocumentJob(
  orgId: string,
  taskId: string,
  options: { intervalMs?: number; maxAttempts?: number } = {},
): Promise<DocumentJobStatus> {
  const { intervalMs = 1500, maxAttempts = 40 } = options
  for (let attempt = 0; attempt < maxAttempts; attempt += 1) {
    const job = await getDocumentJob(orgId, taskId)
    if (!PENDING.has(job.status)) {
      if (job.status === 'failed') {
        throw new Error(job.error ?? 'Ошибка генерации документа')
      }
      return job
    }
    await new Promise((resolve) => {
      setTimeout(resolve, intervalMs)
    })
  }
  throw new Error('Превышено время ожидания генерации')
}