export type RiskLevel = {
  code: string
  label: string
  min: number | null
  max: number | null
}

export type RiskCard = {
  id: string
  title: string
  status: string
  position_title: string
  hazard_code: string
  severity: number
  probability: number
  risk_score: number
  risk_level: RiskLevel
  residual_severity?: number | null
  residual_probability?: number | null
  residual_risk_score?: number | null
  residual_risk_level?: RiskLevel | null
  control_measures?: unknown[]
  payload: Record<string, unknown>
}