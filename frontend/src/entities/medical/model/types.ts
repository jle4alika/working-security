export type MedicalCampaign = {
  id: string
  title: string
  status: string
  campaign_year: number | null
  campaign_kind: string
  workflow_status: string
  payload: Record<string, unknown>
}

export type MedicalCreateBody = {
  title: string
  status?: string
  payload?: Record<string, unknown>
}

export type MedicalPatchBody = {
  title?: string | null
  status?: string | null
  campaign_year?: number | null
  campaign_kind?: string | null
  workflow_status?: string | null
  payload?: Record<string, unknown> | null
}

export type EligibleEmployeesPreview = {
  campaign_id: string
  selection_rule: string
  total_employees: number
  preview: {
    employee_id: string
    full_name: string
    position_title: string
  }[]
}