import { statusLabel } from '@/shared/lib/ru-labels'

const WORKFLOW_LABELS: Record<string, string> = {
  in_review: 'На проверке',
  draft: 'Черновик',
  published: 'Опубликовано',
  archived: 'В архиве',
}

export function instructionWorkflowLabel(status: string | null | undefined): string {
  if (status && WORKFLOW_LABELS[status]) return WORKFLOW_LABELS[status]
  return statusLabel(status)
}

export function formatIsoDate(value: string | null | undefined): string | null {
  if (!value) return null
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return null
  return date.toLocaleString('ru-RU', { dateStyle: 'medium', timeStyle: 'short' })
}
