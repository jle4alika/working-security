import type { ModuleItem } from '@/shared/model/module-item'

export type DocumentPackRun = ModuleItem

export type DocumentPackDeliverable = {
  code: string
  title: string
  template_code?: string | null
}

export type QuestionnaireUploadResult = {
  run_id: string
  gaps: string[]
  questionnaire_complete: boolean
}

export type GeneratePackResult = {
  async: boolean
  task_id: string
  run_id: string
  gaps: string[]
  job_path: string
}