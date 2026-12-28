export type InstructionContentFields = {
  profession: string
  department: string
  approver_name: string
  general_requirements: string
  duties: string
  hazards: string
  emergency_actions: string
}

export const emptyInstructionContent = (): InstructionContentFields => ({
  profession: '',
  department: '',
  approver_name: '',
  general_requirements: '',
  duties: '',
  hazards: '',
  emergency_actions: '',
})

const FIELD_KEYS = Object.keys(emptyInstructionContent()) as (keyof InstructionContentFields)[]

export function instructionContentFromPayload(
  payload: Record<string, unknown> | undefined,
): InstructionContentFields {
  const base = emptyInstructionContent()
  if (!payload) return base
  for (const key of FIELD_KEYS) {
    const raw = payload[key]
    if (typeof raw === 'string') base[key] = raw
  }
  return base
}

export function instructionContentToPayload(
  fields: InstructionContentFields,
): Record<string, string> {
  const payload: Record<string, string> = {}
  for (const key of FIELD_KEYS) {
    const value = fields[key].trim()
    if (value) payload[key] = value
  }
  return payload
}

export function instructionContentIsComplete(fields: InstructionContentFields): boolean {
  return Boolean(
    fields.profession.trim() &&
      fields.duties.trim() &&
      fields.general_requirements.trim(),
  )
}