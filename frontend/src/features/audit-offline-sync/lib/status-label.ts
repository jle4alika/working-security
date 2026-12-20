import type { AuditDraftQueueStatus } from '@/features/audit-offline-sync/model/types'

export function queueStatusLabel(status: AuditDraftQueueStatus, skipReason?: string): string {
  if (status === 'queued') return 'В очереди'
  if (status === 'syncing') return 'Синхронизация…'
  if (status === 'synced') return 'Синхронизировано'
  if (status === 'error') return 'Ошибка синхронизации'
  if (status === 'skipped' && skipReason === 'conflict_server_kept') {
    return 'Пропущено: сервер сохранил свою версию'
  }
  if (status === 'skipped') return `Пропущено: ${skipReason || 'конфликт'}`
  return status
}

export function skipReasonLabel(reason: string): string {
  if (reason === 'conflict_server_kept') {
    return 'conflict_server_kept — сервер сохранил свою версию'
  }
  return reason
}
