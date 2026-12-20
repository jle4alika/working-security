import type { PlanItemStatus } from '@/entities/ot-plan/model/types'

const ITEM_STATUS_LABELS: Record<PlanItemStatus, string> = {
  planned: 'Запланировано',
  in_progress: 'В работе',
  done: 'Выполнено',
  cancelled: 'Отменено',
}

const SOURCE_TYPE_LABELS: Record<string, string> = {
  manual: 'Вручную',
  audit: 'Аудит по чек-листу',
  prescription: 'Предписания и контроль',
  risk: 'Оценка профессиональных рисков',
  sout: 'СОУТ',
  incident: 'Происшествие',
  sfr: 'СФР',
  forecast: 'Прогноз',
}

export function planItemStatusLabel(status: PlanItemStatus): string {
  return ITEM_STATUS_LABELS[status] ?? status
}

export function planSourceTypeLabel(sourceType: string): string {
  return SOURCE_TYPE_LABELS[sourceType] ?? sourceType
}