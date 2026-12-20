export type AdminAuditLogItem = {
  id: string
  actor_user_id: string
  action: string
  entity_type: string
  entity_id: string | null
  payload: Record<string, unknown> | null
  created_at: string | null
}

export type AdminAuditLogResponse = {
  total: number
  limit: number
  offset: number
  items: AdminAuditLogItem[]
}

export type AdminLeadConnection = {
  id: string
  email: string
  status: string
  kind: string
  tariff_preset?: string | null
  organization_name?: string
  contact_method?: string
  org_count?: number | null
}

export type AdminLeadSpecialTariff = {
  id: string
  email: string
  status: string
  basis_type: string
}

export type AdminLeadsResponse = {
  connection: AdminLeadConnection[]
  special_tariff: AdminLeadSpecialTariff[]
}

export type ReferenceEdition = {
  id: string
  code: string
  version: string
  published_at: string | null
  source_uri: string | null
}

export type ChecklistItem = {
  id: string
  text: string
  edition_id: string | null
  edition: ReferenceEdition | null
  industry_block: string
  penalties: Record<string, unknown>
}

export type SfrActivity = {
  id: string
  code: string
  title: string
  norm_ref: string
  is_active: boolean
}

export type SfrActivityPatch = {
  title?: string
  norm_ref?: string
  is_active?: boolean
}

export type RiskLevelThreshold = {
  code: string
  label: string
  min: number
  max: number
}

export type RiskLevelsResponse = {
  levels: RiskLevelThreshold[]
  defaults: RiskLevelThreshold[]
}

export type LeadStatus = 'new' | 'in_progress' | 'approved' | 'rejected'

export type ChecklistCreateBody = {
  text: string
  edition_id?: string | null
  industry_block?: string
  penalties?: Record<string, number>
}

export type ChecklistImportResult = {
  imported_count: number
  items: ChecklistItem[]
}

export type ReferenceImportKind =
  | 'appendix_g_employees'
  | 'appendix_g_training_programs'
  | 'appendix_g_medical_factors'
  | 'appendix_g_ppe_etn'
  | 'appendix_g_exam_questions'
  | 'appendix_b_forms_manifest'

export type ReferenceImportError = {
  row?: number | null
  field?: string | null
  message: string
}

export type ReferenceImportValidateResult = {
  valid: boolean
  errors: ReferenceImportError[]
  summary: Record<string, unknown>
}

export type ReferenceImportApplyResult = {
  job_id: string
  status: string
  kind: string
  edition_id: string | null
  valid: boolean
  errors: ReferenceImportError[]
  summary: Record<string, unknown>
}

export type ReferenceImportJob = {
  id: string
  status: string
  kind: string
  edition_id: string | null
  errors: ReferenceImportError[]
  stats: Record<string, unknown>
  finished_at: string | null
}