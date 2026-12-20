import type { ModuleCode } from '@/shared/config/modules'
import { MODULE_DEFINITIONS } from '@/shared/config/modules'

/** Сегмент URL модуля: M01 → m01 */
export function modulePathSegment(code: ModuleCode): string {
  return code.toLowerCase()
}

export function cabinetModulePath(orgId: string, code: ModuleCode): string {
  return `/cabinet/${orgId}/${modulePathSegment(code)}`
}

export function parseModuleSegment(segment: string): ModuleCode | undefined {
  const normalized = segment.toUpperCase()
  if (MODULE_DEFINITIONS.some((m) => m.code === normalized)) {
    return normalized as ModuleCode
  }
  return undefined
}