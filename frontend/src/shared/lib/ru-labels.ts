const STATUS_LABELS: Record<string, string> = {
  draft: 'Черновик',
  active: 'Действует',
  published: 'Опубликовано',
  closed: 'Закрыто',
  cancelled: 'Отменено',
  canceled: 'Отменено',
  planned: 'Запланировано',
  in_progress: 'В работе',
  done: 'Выполнено',
  completed: 'Завершено',
  pending: 'Ожидает',
  pending_activation: 'Ожидает активации',
  queued: 'В очереди',
  running: 'Выполняется',
  processing: 'Обрабатывается',
  failed: 'Не выполнено',
  error: 'Ошибка',
  success: 'Готово',
  succeeded: 'Готово',
  open: 'Открыто',
  overdue: 'Просрочено',
  trial: 'Пробный период',
  trialing: 'Пробный период',
  expired: 'Истекла',
  archived: 'В архиве',
  issued: 'Выдан',
  annulled: 'Аннулирован',
  void: 'Аннулирован',
  revoked: 'Отозван',
  new: 'Новая',
  created: 'Создано',
  approved: 'Утверждено',
  rejected: 'Отклонено',
  submitted: 'Отправлено',
  review: 'На проверке',
  ready: 'Готово',
  building: 'Собирается',
  generated: 'Сформировано',
  partial: 'Есть пробелы',
  daily: 'Ежедневный допуск',
  extended: 'Продлён',
  paid: 'Оплачено',
  unpaid: 'Не оплачено',
  blocked: 'Заблокировано',
  inactive: 'Не активно',
  enabled: 'Включено',
  disabled: 'Выключено',
  no_data: 'Нет данных',
  high: 'Высокий',
  medium: 'Средний',
  low: 'Низкий',
  warning: 'Есть замечания',
  attention: 'Нужно внимание',
  ok: 'В норме',
  due: 'Подошёл срок',
  refused: 'Отказ',
  exemption: 'Медотвод',
  immune: 'Есть иммунитет',
}

const IMPORT_TYPE_LABELS: Record<string, string> = {
  zup_employees: 'Выгрузка из 1С:ЗУП',
  employees_excel: 'Таблица Excel',
}

export function statusLabel(status: string | null | undefined): string {
  if (!status) return '—'
  return STATUS_LABELS[status] ?? (hasCyrillic(status) ? status : 'Статус уточняется')
}

export function importTypeLabel(importType: string | null | undefined): string {
  if (!importType) return '—'
  return IMPORT_TYPE_LABELS[importType] ?? (hasCyrillic(importType) ? importType : 'Файл импорта')
}

export function readableError(error: unknown, fallback: string): string {
  const raw = error instanceof Error ? error.message.trim() : ''
  if (!raw || !hasCyrillic(raw)) return fallback
  return raw
}

function hasCyrillic(value: string): boolean {
  return /[А-Яа-яЁё]/.test(value)
}
