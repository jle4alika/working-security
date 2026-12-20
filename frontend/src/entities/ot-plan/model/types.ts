export type PlanItemStatus = 'planned' | 'in_progress' | 'done' | 'cancelled'

export type OtPlanItem = {
  id: string
  title: string
  source_type: string
  source_id: string | null
  item_status: PlanItemStatus
  due_date: string | null
  responsible_employee_id: string | null
  payload: Record<string, unknown>
}

export type OtAnnualPlan = {
  id: string
  plan_year: number
  title: string
  items: OtPlanItem[]
}

export type OtBudgetLine = {
  id: string
  category: string
  planned_amount_kopecks: number
  actual_amount_kopecks: number
}

export type BudgetTk225Comparison = {
  planned_kopecks: number
  payroll_kopecks: number
  threshold_kopecks: number
  meets_tk225_minimum: boolean
}

export type DocumentExportResult = {
  template_code: string
  file_id: string
  size_bytes: number
  mime_type: string
  download_path: string
}