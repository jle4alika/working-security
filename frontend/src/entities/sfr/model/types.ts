export type SfrCalculationMode = 'rate_20' | 'rate_30' | 'three_year'

export type SfrCaseSummary = {
  calculated_limit_kopecks: number
  used_amount_kopecks: number
  remaining_kopecks: number
  limit_exceeded: boolean
  warning: string
}

export type SfrCaseListItem = {
  id: string
  title: string
  status: string
  payload?: Record<string, unknown>
}

export type SfrCase = {
  id: string
  title: string
  status: string
  fiscal_year: number
  calculation_mode: SfrCalculationMode
  payroll_fund_kopecks: number
  calculated_limit_kopecks: number
  used_amount_kopecks: number
  report_deadline: string | null
  payload: Record<string, unknown>
  calculation?: SfrCaseSummary
}

export type SfrTransfer = {
  id: string
  source_module: string
  source_record_id: string | null
  amount_kopecks: number
  note: string
}

export type DocumentExportResult = {
  template_code: string
  file_id: string
  size_bytes: number
  mime_type: string
  download_path: string
}