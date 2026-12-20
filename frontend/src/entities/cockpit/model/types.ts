export type CockpitDirectionStatus = 'ok' | 'warning' | 'attention' | 'no_data'

export type CockpitDirection = {
  value: number | null
  status: CockpitDirectionStatus
  weight: number
  empty_reason?: string
  metrics?: Record<string, number>
}

export type CockpitTask = {
  id: string
  kind: string
  title: string
  status: string
  organization_id?: string | null
  source_module?: string
  due_date?: string | null
  employee_id?: string | null
}

export type CockpitSummary = {
  global_index: number | null
  directions: Record<string, CockpitDirection>
  weights_note: string
  tasks: CockpitTask[]
  snapshot_updated?: boolean
}

export type CockpitRadar = {
  organization_id: string
  global_index: number | null
  directions: Record<string, CockpitDirection>
  weights_note: string
  problems: Array<{ kind: string; count: number; severity: string }>
  expense_forecast: { status: string; empty_reason?: string }
}

export type CockpitFeedEvent = {
  id: string
  occurred_at: string
  kind: string
  title: string
  organization_id: string
}

export type CockpitFeed = {
  days: number
  events: CockpitFeedEvent[]
  empty_reason?: string
}

export type DocumentExportResult = {
  template_code: string
  file_id: string
  size_bytes: number
  mime_type: string
  download_path: string
}

export type CockpitShareResponse = {
  public_url: string
  expires_at: string
}

export type PublicCockpitSnapshot = {
  resource_type: string
  expires_at: string | null
  organization_id: string
  organization_name: string
  radar: {
    global_index: number | null
    directions: Record<string, CockpitDirection>
    problems: Array<{ kind: string; count: number; severity: string }>
    weights_note?: string
  }
  feed: {
    days: number
    events: Array<{ occurred_at: string; kind: string }>
    empty_reason?: string
  }
}