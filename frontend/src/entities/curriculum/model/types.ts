export type CurriculumProgram = {
  id: string
  title: string
  status: string
  program_type: string
  workflow_status: string
  total_hours: number
  practice_percent: number
  approval_blockers: string[]
  payload: Record<string, unknown>
}

export type CurriculumCreateBody = {
  title: string
  status?: string
  payload?: Record<string, unknown>
}

export type CurriculumPatchBody = {
  title?: string | null
  status?: string | null
  program_type?: string | null
  workflow_status?: string | null
  total_hours?: number | null
  practice_percent?: number | null
  payload?: Record<string, unknown> | null
}

export type Internship = {
  id: string
  title: string
  status: string
  employee_id: string
  program_id: string | null
  required_shifts: number
  payload: Record<string, unknown>
}

export type InternshipBody = {
  title: string
  employee_id: string
  program_id?: string | null
  required_shifts?: number
  payload?: Record<string, unknown>
}

export type ShiftReadiness = {
  order_id: string
  employee_id: string
  required_shifts: number
  counted_shifts: number
  ready: boolean
  from_date: string
  to_date: string
}