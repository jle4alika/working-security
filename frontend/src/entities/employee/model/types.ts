export type Employee = {
  id: string
  full_name: string
  position_title: string
  department_id: string | null
  meta: Record<string, unknown>
  archived: boolean
  duplicate_warning?: boolean
}

export type EmployeeBody = {
  full_name: string
  position_title?: string
  department_id?: string | null
  meta?: Record<string, unknown>
}

export type EmployeePatchBody = {
  full_name?: string | null
  position_title?: string | null
  department_id?: string | null
  meta?: Record<string, unknown> | null
  archived?: boolean | null
}

export type TrainingEligibility = {
  employee_id: string
  on_date: string
  allowed: boolean
  reason: string | null
  port: string
  port_impl: string
}

export type ImportJob = {
  job_id: string
  id: string
  import_type: string
  title: string
  status: string
  source_type: string
  payload: Record<string, unknown>
}