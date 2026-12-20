import type { CockpitDirection } from '@/entities/cockpit/model/types'

export function hasAnyDirectionValue(directions: Record<string, CockpitDirection> | undefined): boolean {
  if (!directions) return false
  return Object.values(directions).some((d) => d.value != null)
}

/** Не показываем «0», если все направления без значения. */
export function formatCockpitGlobalIndex(
  index: number | null | undefined,
  directions?: Record<string, CockpitDirection>,
): string {
  const hasValue = hasAnyDirectionValue(directions)
  if (index == null || (!hasValue && index === 0)) {
    return 'Нет данных'
  }
  return String(index)
}