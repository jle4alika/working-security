import type { AuditDraftQueueStatus } from '@/features/audit-offline-sync/model/types'

export function queueStatusLabel(status: AuditDraftQueueStatus, skipReason?: string): string {
  if (status === 'queued') return 'В очереди'
  if (status === 'syncing') return 'Синхронизация…'
  if (status === 'synced') return 'Синхронизировано'
  if (status === 'error') return 'Ошибка синхронизации'
  if (status === 'skipped' && skipReason === 'conflict_server_kept') {
    return 'Пропущено: сервер сохранил свою версию'
  }
  if (status === 'skipped') return `Пропущено: ${skipReasonLabel(skipReason ?? '') || 'из‑за расхождения данных'}`
  return 'Требует внимания'
}

export function skipReasonLabel(reason: string): string {
  if (reason === 'conflict_server_kept') {
    return 'В кабинете уже есть более новая версия — локальные правки не перезаписали её'
  }
  if (!reason || !/[А-Яа-яЁё]/.test(reason)) {
    return 'Запись не отправлена — уточните состояние в кабинете'
  }
  return reason
}
