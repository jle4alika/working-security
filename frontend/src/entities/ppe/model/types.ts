export type PpeIssue = {
  id: string
  title: string
  status: string
  employee_id: string | null
  etn_profession_code: string
  ppe_norm_code: string
  issue_date: string | null
  wear_days: number
  size_label?: string
  source_risk_card_id?: string | null
  replacement_due_date: string | null
  replacement_overdue: boolean
  payload: Record<string, unknown>
}

export type EtnSearchItem = {
  code: string
  title: string
  score?: number
}

export type EtnSearchResponse = {
  items: EtnSearchItem[]
}

export type OverdueReplacementsResponse = {
  items: PpeIssue[]
  count: number
}