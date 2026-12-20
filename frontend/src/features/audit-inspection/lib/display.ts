const PENALTY_LABELS: Record<string, string> = {
  dl: 'должностное лицо',
  ip: 'ИП',
  ul: 'юридическое лицо',
}

export function formatPenalties(penalties: Record<string, number> | undefined): string {
  if (!penalties) return '—'
  const parts = Object.entries(penalties)
    .filter((entry): entry is [string, number] => {
      const [key, amount] = entry
      return Boolean(PENALTY_LABELS[key]) && typeof amount === 'number' && Number.isFinite(amount)
    })
    .map(([key, amount]) => `${PENALTY_LABELS[key]}: ${amount}`)
  return parts.length > 0 ? parts.join(', ') : '—'
}

export function formatIsoDate(value: unknown): string | null {
  if (typeof value !== 'string' || !value.trim()) return null
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return null
  return date.toLocaleString('ru-RU', { dateStyle: 'medium', timeStyle: 'short' })
}

export function checklistOptionLabel(text: string | null | undefined): string {
  const trimmed = text?.trim() ?? ''
  return trimmed || 'Пункт без формулировки'
}
