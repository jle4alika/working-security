export type ModuleGroupKey =
  | 'docs_control'
  | 'workforce'
  | 'conditions'
  | 'planning'
  | 'extended'

export type ModuleCode =
  | 'M01'
  | 'M02'
  | 'M03'
  | 'M04'
  | 'M05'
  | 'M06'
  | 'M07'
  | 'M08'
  | 'M09'
  | 'M10'
  | 'M11'
  | 'M12'
  | 'M13'
  | 'M14'
  | 'M15'
  | 'M16'
  | 'M17'
  | 'M18'
  | 'M19'
  | 'M20'
  | 'M21'

export type ModuleDefinition = {
  code: ModuleCode
  slug: string
  title: string
  groupKey: ModuleGroupKey
  isExtended: boolean
}

export type ModuleGroup = {
  key: ModuleGroupKey
  title: string
  order: number
}

/** Пять групп каталога по ТЗ §4.1 */
export const MODULE_GROUPS: readonly ModuleGroup[] = [
  { key: 'docs_control', title: 'Документы и контроль', order: 1 },
  { key: 'workforce', title: 'Учёт и обучение', order: 2 },
  { key: 'conditions', title: 'Условия труда и риски', order: 3 },
  { key: 'planning', title: 'Планирование и бюджет', order: 4 },
  { key: 'extended', title: 'Расширенные модули (M18–M21)', order: 5 },
] as const

/** Коды M01–M21, согласованы с backend seed_catalog. */
export const MODULE_DEFINITIONS: readonly ModuleDefinition[] = [
  { code: 'M01', groupKey: 'docs_control', title: 'Аудит по чек-листу', slug: 'audit', isExtended: false },
  { code: 'M02', groupKey: 'docs_control', title: 'Предписания и контроль', slug: 'prescriptions', isExtended: false },
  { code: 'M03', groupKey: 'docs_control', title: 'Инструкции', slug: 'instructions', isExtended: false },
  { code: 'M04', groupKey: 'docs_control', title: 'Пакет документов', slug: 'document-pack', isExtended: false },
  { code: 'M05', groupKey: 'workforce', title: 'Работники и обучение', slug: 'training', isExtended: false },
  { code: 'M06', groupKey: 'workforce', title: 'Программы и стажировки', slug: 'curricula', isExtended: false },
  { code: 'M07', groupKey: 'workforce', title: 'Табель Т-13', slug: 'timesheet', isExtended: false },
  { code: 'M08', groupKey: 'workforce', title: 'Медосмотры', slug: 'medical', isExtended: false },
  { code: 'M09', groupKey: 'workforce', title: 'Прививки', slug: 'vaccination', isExtended: false },
  { code: 'M10', groupKey: 'conditions', title: 'Оценка профессиональных рисков', slug: 'risks', isExtended: false },
  { code: 'M11', groupKey: 'conditions', title: 'СОУТ', slug: 'sout', isExtended: false },
  { code: 'M12', groupKey: 'conditions', title: 'Средства индивидуальной защиты', slug: 'ppe', isExtended: false },
  { code: 'M13', groupKey: 'conditions', title: 'Происшествия и микротравмы', slug: 'incidents', isExtended: false },
  { code: 'M14', groupKey: 'conditions', title: 'Наряды-допуски', slug: 'work-permits', isExtended: false },
  { code: 'M15', groupKey: 'planning', title: 'Пульт специалиста', slug: 'cockpit', isExtended: false },
  { code: 'M16', groupKey: 'planning', title: 'План мероприятий и бюджет', slug: 'ot-plan', isExtended: false },
  { code: 'M17', groupKey: 'planning', title: 'Возмещение из СФР', slug: 'sfr', isExtended: false },
  { code: 'M18', groupKey: 'extended', title: '3D-карта предприятия', slug: 'plant3d', isExtended: true },
  { code: 'M19', groupKey: 'extended', title: 'Экзаменатор', slug: 'exams', isExtended: true },
  { code: 'M20', groupKey: 'extended', title: 'Учебный чат-бот', slug: 'chatbot', isExtended: true },
  { code: 'M21', groupKey: 'extended', title: 'Оборудование и испытания', slug: 'equipment', isExtended: true },
] as const

export function getModuleByCode(code: string): ModuleDefinition | undefined {
  return MODULE_DEFINITIONS.find((m) => m.code === code)
}

export function getModuleBySlug(slug: string): ModuleDefinition | undefined {
  return MODULE_DEFINITIONS.find((m) => m.slug === slug)
}

export function modulesByGroup(groupKey: ModuleGroupKey): ModuleDefinition[] {
  return MODULE_DEFINITIONS.filter((m) => m.groupKey === groupKey)
}