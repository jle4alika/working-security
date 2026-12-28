export type VaccinationEvent = {
  id: string
  title: string
  status: string
  employee_id: string | null
  vaccine_code: string
  event_date: string | null
  record_status: string
  effective_record_status: string
  next_due_date: string | null
  dose_number: number | null
  schedule_year: number | null
  payload: Record<string, unknown>
}

export type VaccinationCreateBody = {
  title: string
  status?: string
  payload?: {
    employee_id?: string
    vaccine_code?: string
    event_date?: string
    record_status?: string
    schedule_year?: number
  }
}

export type VaccinationCalendarMonth = {
  month: number
  events: VaccinationEvent[]
}

export type VaccinationCalendar = {
  year: number
  months: VaccinationCalendarMonth[]
}

export type VaccinationOverdue = {
  items: VaccinationEvent[]
  count: number
}

export type BulkVaccinationEntry = {
  employee_id: string
  vaccine_code: string
  event_date: string
  record_status?: string
  next_due_date?: string | null
  dose_number?: number | null
}

export type BulkVaccinationBody = {
  visit_title?: string
  schedule_year?: number | null
  entries: BulkVaccinationEntry[]
}

export type BulkVaccinationResult = {
  created_count: number
  items: VaccinationEvent[]
}

export type EmployeeVaccinationCard = {
  employee_id: string
  full_name: string
  events: VaccinationEvent[]
  overdue_count: number
}

export type VaccinationPatchBody = {
  record_status?: string
  title?: string
  vaccine_code?: string
  event_date?: string
  next_due_date?: string | null
  employee_id?: string | null
}