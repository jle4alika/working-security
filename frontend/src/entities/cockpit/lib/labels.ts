import type { CockpitDirectionStatus } from '@/entities/cockpit/model/types'

const DIRECTION_TITLES: Record<string, string> = {
  training: 'Работники и обучение',
  medical: 'Медосмотры',
  prescriptions: 'Предписания и контроль',
  audit: 'Аудит по чек-листу',
}

const EMPTY_REASON_LABELS: Record<string, string> = {
  medical_overdue_not_computed: 'Просрочки медосмотров смотрите в разделе «Медосмотры».',
  audit_overdue_not_computed: 'Просрочки проверок смотрите в разделе «Аудит по чек-листу».',
  expense_forecast_not_implemented:
    'Прогноз появится, когда в плане мероприятий будут суммы. Заполните бюджет в разделе плана.',
  no_organizations: 'Нет организаций для ленты событий',
  no_prescription_rounds: 'Нет обходов предписаний',
  no_open_prescription_violations: 'Нет открытых нарушений',
  no_training_sessions: 'Нет сессий обучения',
  training_due_dates_not_in_payload: 'В карточках обучения нет сроков. Укажите дату в реестре работников.',
}

const STATUS_LABELS: Record<CockpitDirectionStatus, string> = {
  ok: 'Хорошо',
  warning: 'Замечания',
  attention: 'Внимание',
  no_data: 'Нет данных',
}

const TASK_KIND_LABELS: Record<string, string> = {
  onboarding: 'Настройка кабинета',
  prescription_overdue: 'Просроченное предписание',
  training_overdue: 'Просроченное обучение',
  timesheet_blocks_training: 'Табель мешает допустить к обучению',
  overdue_sources: 'Просроченные источники',
  incident: 'Происшествие',
  work_permit: 'Наряд-допуск',
}

const WEIGHTS_NOTE_LABELS: Record<string, string> = {
  equal_weights_no_config_rules: 'Направления учитываются одинаково: отдельные веса ещё не заданы.',
}

const FEED_KIND_LABELS: Record<string, string> = {
  incident: 'Происшествие',
  work_permit: 'Наряд-допуск',
  prescription_overdue: 'Просрочка предписания',
}

export function cockpitDirectionTitle(code: string): string {
  return DIRECTION_TITLES[code] ?? 'Направление'
}

export function cockpitWeightsNote(note: string | undefined): string {
  if (!note) return 'Веса направлений пока не заданы.'
  return WEIGHTS_NOTE_LABELS[note] ?? (note.includes('_') ? 'Веса направлений заданы одинаково.' : note)
}

export function cockpitEmptyReasonLabel(reason: string | undefined): string {
  if (!reason) return 'Данных пока нет. Заполните связанные модули — сводка обновится сама.'
  return (
    EMPTY_REASON_LABELS[reason] ??
    'Данных пока нет. Проверьте, что в связанных модулях есть записи и сроки.'
  )
}

export function cockpitStatusLabel(status: CockpitDirectionStatus): string {
  return STATUS_LABELS[status] ?? 'Нет оценки'
}

export function cockpitTaskKindLabel(kind: string): string {
  return TASK_KIND_LABELS[kind] ?? 'Задача'
}

const METRIC_LABELS: Record<string, string> = {
  overdue_count: 'Просрочено',
  timesheet_blocks_count: 'Табель не даёт допустить к обучению',
}

export function cockpitMetricLabel(key: string): string {
  return METRIC_LABELS[key] ?? 'Показатель'
}

export function cockpitFeedKindLabel(kind: string): string {
  return FEED_KIND_LABELS[kind] ?? TASK_KIND_LABELS[kind] ?? 'Событие'
}

export function cockpitIndexScaleHint(value: number | null): string {
  if (value == null) return ''
  if (value >= 80) return 'Хорошо (≥80)'
  if (value >= 60) return 'Замечания (60–79)'
  return 'Требует внимания (<60)'
}