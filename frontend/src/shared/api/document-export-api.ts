import { apiRequest } from '@/shared/api/client'
import { downloadOrgFile } from '@/shared/api/files-api'
import { pollDocumentJob } from '@/shared/api/jobs-api'

export type DocumentExportResult = {
  async: boolean
  task_id?: string
  file_id?: string
  download_path?: string
  mime_type?: string
  size_bytes?: number
  template_code?: string
}

export async function requestAndDownloadDocument(
  orgId: string,
  postPath: string,
  filename: string,
  options: { useAsync?: boolean } = {},
): Promise<void> {
  const suffix = options.useAsync ? '?async=true' : ''
  const result = await apiRequest<DocumentExportResult>(`${postPath}${suffix}`, { method: 'POST' })
  if (result.async && result.task_id) {
    const job = await pollDocumentJob(orgId, result.task_id)
    if (!job.file_id) {
      throw new Error('Файл не получен из задачи')
    }
    await downloadOrgFile(orgId, job.file_id, filename)
    return
  }
  if (!result.file_id) {
    throw new Error('Файл не получен')
  }
  await downloadOrgFile(orgId, result.file_id, filename)
}