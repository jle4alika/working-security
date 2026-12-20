import { statusLabel } from '@/shared/lib/ru-labels'

export type QuestionnaireFields = {
  orgName: string
  inn: string
  address: string
  headFio: string
  employeeCount: string
  otSpecialistFio: string
  otSpecialistPosition: string
  dangerousWorks: boolean
}

export type QuestionnaireSheets = Record<string, Record<string, unknown>>

const GAP_LABELS: Record<string, string> = {
  'лист:general': 'Не заполнен раздел «Организация»',
  'лист:employees': 'Не заполнен раздел «Работники»',
  'лист:responsible': 'Не заполнен раздел «Ответственные»',
  'лист:dangerous_works': 'Не заполнен раздел «Опасные работы»',
  'general.org_name': 'Укажите название организации',
  'general.inn': 'Укажите ИНН',
  'general.address': 'Укажите адрес',
  'general.head_fio': 'Укажите ФИО руководителя',
  'employees.employee_count': 'Укажите численность работников',
  'responsible.ot_specialist_fio': 'Укажите ФИО специалиста по охране труда',
  'responsible.ot_specialist_position': 'Укажите должность специалиста по охране труда',
}

export function emptyQuestionnaireFields(): QuestionnaireFields {
  return {
    orgName: '',
    inn: '',
    address: '',
    headFio: '',
    employeeCount: '',
    otSpecialistFio: '',
    otSpecialistPosition: '',
    dangerousWorks: false,
  }
}

function sheetOf(raw: unknown): Record<string, unknown> | null {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return null
  return raw as Record<string, unknown>
}

function readString(sheet: Record<string, unknown> | null, ...keys: string[]): string {
  if (!sheet) return ''
  for (const key of keys) {
    const value = sheet[key]
    if (typeof value === 'string' && value.trim()) return value
    if (typeof value === 'number' && Number.isFinite(value)) return String(value)
  }
  return ''
}

export function questionnaireFromUnknown(raw: unknown): QuestionnaireFields {
  const base = emptyQuestionnaireFields()
  const root = sheetOf(raw)
  if (!root) return base
  const general = sheetOf(root.general) ?? sheetOf(root.org)
  const employees = sheetOf(root.employees) ?? sheetOf(root.workers)
  const responsible = sheetOf(root.responsible)
  const dangerous = sheetOf(root.dangerous_works)
  return {
    orgName: readString(general, 'org_name', 'name'),
    inn: readString(general, 'inn'),
    address: readString(general, 'address'),
    headFio: readString(general, 'head_fio'),
    employeeCount: readString(employees, 'employee_count', 'headcount'),
    otSpecialistFio: readString(responsible, 'ot_specialist_fio', 'ot_specialist'),
    otSpecialistPosition: readString(responsible, 'ot_specialist_position'),
    dangerousWorks: dangerous?.has === true,
  }
}

export function sheetsFromFields(fields: QuestionnaireFields): QuestionnaireSheets {
  return {
    general: {
      org_name: fields.orgName.trim(),
      inn: fields.inn.trim(),
      address: fields.address.trim(),
      head_fio: fields.headFio.trim(),
    },
    employees: {
      employee_count: fields.employeeCount.trim(),
    },
    responsible: {
      ot_specialist_fio: fields.otSpecialistFio.trim(),
      ot_specialist_position: fields.otSpecialistPosition.trim(),
    },
    dangerous_works: {
      has: fields.dangerousWorks,
    },
  }
}

export function documentPackStatusLabel(status: string | null | undefined): string {
  if (status === 'questionnaire') return 'Анкета загружена'
  return statusLabel(status)
}

export function questionnaireGapLabel(gap: string): string {
  if (GAP_LABELS[gap]) return GAP_LABELS[gap]
  if (/[А-Яа-яЁё]/.test(gap)) return gap
  return 'В анкете есть незаполненное поле'
}

export function asStringList(value: unknown): string[] {
  if (!Array.isArray(value)) return []
  return value.filter((item): item is string => typeof item === 'string' && item.length > 0)
}
