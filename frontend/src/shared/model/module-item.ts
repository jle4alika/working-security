/** Скелет CRUD-модулей: GET/POST …/audit и аналоги (handoff). */
export type ModuleItem = {
  id: string
  title: string
  status: string
  payload?: Record<string, unknown>
}

export type ModuleItemBody = {
  title: string
  status?: string
  payload?: Record<string, unknown>
}

/** Тело POST скелета модуля. Совпадает с ModuleItemBody. */
export type ModuleItemCreate = ModuleItemBody