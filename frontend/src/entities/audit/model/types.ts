export type AuditListItem = {
  id: string
  title: string
  status: string
  payload?: Record<string, unknown>
}

export type AuditChecklistItem = {
  id: string
  text: string
  industry_block?: string | null
  penalties?: Record<string, number>
  edition_id?: string | null
}

export type AuditItemResult = {
  id: string
  checklist_item_id?: string | null
  checklist_text?: string | null
  answer: string
  legal_basis: string
  penalties?: Record<string, number>
  photo_file_ids: string[]
  updated_at?: string | null
}

export type RemediationPlan = {
  status: string
  payload: Record<string, unknown>
}

export type AuditShareResponse = {
  public_url: string
  expires_at: string
}

export type AuditSyncItemResult = {
  client_id?: string
  checklist_item_id?: string
  answer: string
  legal_basis?: string
  basis?: string
  penalties?: Record<string, number>
  photo_file_ids?: string[]
  updated_at?: string
}

export type AuditSyncItem = {
  client_id?: string
  title?: string
  status?: string
  updated_at?: string
  item_results?: AuditSyncItemResult[]
}

export type AuditSyncSynced = {
  client_id: string | null
  server_id: string
  action: 'created' | 'updated'
}

export type AuditSyncSkipped = {
  client_id: string
  server_id: string
  reason: string
}

export type AuditSyncResponse = {
  synced: AuditSyncSynced[]
  skipped: AuditSyncSkipped[]
  synced_count: number
}

export type PublicAuditReport = {
  resource_type: string
  expires_at: string | null
  audit: {
    title: string
    status: string
    inspection_date?: string | null
    penalties?: Record<string, number>
    items: Array<{
      text: string
      answer: string
      legal_basis?: string
      penalties?: Record<string, number>
    }>
    remediation_status?: string | null
  }
}