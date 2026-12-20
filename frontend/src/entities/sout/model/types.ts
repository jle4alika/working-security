export type SoutWorkplace = {
  id: string
  title: string
  status: string
  workplace_number: string
  factor_group: number | null
  assessment_class: number | null
  employee_id: string | null
  payload: Record<string, unknown>
}

export type SoutImportJob = {
  id: string
  title: string
  status: string
  source_type: string
  column_mapping: Record<string, string>
  payload: Record<string, unknown>
}

export type SoutImportCommitResult = {
  job_id: string
  status: string
  workplaces_created: number
}