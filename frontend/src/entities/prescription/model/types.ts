export type PrescriptionRound = {
  id: string
  title: string
  status: string
  stage: string
  audit_inspection_id?: string | null
  workflow_status: string
  has_overdue_violations: boolean
  payload?: Record<string, unknown>
  violations?: PrescriptionViolation[]
}

export type PrescriptionViolation = {
  id: string
  department_name: string
  measure: string
  due_date?: string | null
  remediated_at?: string | null
  overdue: boolean
  checklist_item_id?: string | null
}