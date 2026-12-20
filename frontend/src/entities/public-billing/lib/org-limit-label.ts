/** Подпись лимита организаций. `null` в каталоге — тариф без потолка (Максимум). */
export function orgLimitLabel(orgLimit: number | null | undefined): string {
  if (orgLimit == null) return 'Без лимита организаций'
  const noun = orgLimit === 1 ? 'организации' : 'организаций'
  return `До ${orgLimit} ${noun}`
}
