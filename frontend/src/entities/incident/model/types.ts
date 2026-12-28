export type IncidentCase = {
  id: string
  title: string
  status: string
  case_kind?: string
  workflow_status?: string
  incident_date?: string | null
  severity?: string
  investigation_due_at?: string | null
  extension_count?: number
  payload: Record<string, unknown>
}

export type IncidentStage = {
  id: string
  stage_key: string
  title: string
  sort_order: number
  is_urgent: boolean
  due_at: string | null
  completed_at: string | null
}

export type IncidentsAnalytics = {
  by_kind: Record<string, number>
  by_severity: Record<string, number>
  days_without_accident: number | null
}

export type IncidentAttachment = {
  id: string
  file_id: string
  caption: string
  mime_type: string
  size_bytes: number
  created_at: string | null
  download_path: string
}