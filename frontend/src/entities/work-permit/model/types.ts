export type WorkPermit = {
  id: string
  title: string
  status: string
  template_kind?: string
  workflow_status?: string
  valid_from?: string | null
  valid_until?: string | null
  copy_of_permit_id?: string | null
  payload: Record<string, unknown>
}

export type PermitValidationPreview = {
  ready: boolean
  blockers: string[]
  participants: {
    employee_id: string
    role: string
    blockers: string[]
  }[]
}