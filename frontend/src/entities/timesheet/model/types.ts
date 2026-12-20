export type TimesheetCell = {
  employee_id: string
  cell_date: string
  time_code: string
  blocks_training: boolean
}

export type TimesheetGrid = {
  year: number
  month: number
  cells: TimesheetCell[]
}

export type DayCellItem = {
  employee_id: string
  cell_date: string
  time_code: string
}

export type T13Export = {
  format: string
  year: number
  month: number
  organization_id: string
  rows: unknown[]
  template_code: string
  xlsx_renderer: string
  file_id?: string
  download_path?: string
  mime_type?: string
  size_bytes?: number
}