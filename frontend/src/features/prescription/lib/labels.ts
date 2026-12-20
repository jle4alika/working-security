import { statusLabel } from '@/shared/lib/ru-labels'

const STAGE_LABELS: Record<string, string> = {
  I: 'Ступень I',
  II: 'Ступень II',
  III: 'Ступень III',
  specialist: 'Специалист по охране труда',
}

const WORKFLOW_LABELS: Record<string, string> = {
  awaiting_remediation: 'Ожидает устранения',
  ready_to_close: 'Можно закрыть',
  prescription_issued: 'Предписание выдано',
}

export function stageLabel(stage: string | null | undefined): string {
  if (!stage) return '—'
  if (STAGE_LABELS[stage]) return STAGE_LABELS[stage]
  if (/[А-Яа-яЁё]/.test(stage)) return stage
  return 'Ступень не указана'
}

export function prescriptionWorkflowLabel(status: string | null | undefined): string {
  if (status && WORKFLOW_LABELS[status]) return WORKFLOW_LABELS[status]
  return statusLabel(status)
}
