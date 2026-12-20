import type { ModuleCode } from '@/shared/config/modules'
import { cabinetModulePath } from '@/shared/config/module-routes'

const KIND_TO_MODULE: Record<string, ModuleCode> = {
  prescription_overdue: 'M02',
  training_overdue: 'M05',
  timesheet_blocks_training: 'M07',
  incident: 'M13',
  work_permit: 'M14',
}

export function taskTargetModule(kind: string, sourceModule?: string): ModuleCode | undefined {
  if (sourceModule && /^M\d{2}$/i.test(sourceModule)) {
    return sourceModule.toUpperCase() as ModuleCode
  }
  return KIND_TO_MODULE[kind]
}

export function taskDeepLink(orgId: string, kind: string, sourceModule?: string): string | undefined {
  const code = taskTargetModule(kind, sourceModule)
  if (!code) return undefined
  return cabinetModulePath(orgId, code)
}