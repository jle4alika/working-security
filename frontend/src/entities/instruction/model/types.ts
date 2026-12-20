export type InstructionProject = {
  id: string
  title: string
  status: string
  workflow_status: string
  published_at?: string | null
  review_due_date?: string | null
  payload?: Record<string, unknown>
}