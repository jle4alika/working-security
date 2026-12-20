import type {
  CockpitDirection,
  CockpitDirectionStatus,
  CockpitFeed,
  CockpitRadar,
  CockpitShareResponse,
  CockpitSummary,
  DocumentExportResult,
  PublicCockpitSnapshot,
} from '@/entities/cockpit/model/types'
import { apiRequest } from '@/shared/api/client'

export function fetchCockpitSummary(): Promise<CockpitSummary> {
  return apiRequest<CockpitSummary>('/cockpit/summary')
}

export function fetchCockpitTasks(): Promise<{ tasks: CockpitSummary['tasks'] }> {
  return apiRequest('/cockpit/tasks')
}

export function fetchCockpitRadar(orgId: string): Promise<CockpitRadar> {
  return apiRequest<CockpitRadar>(`/cockpit/orgs/${orgId}/radar`)
}

export function fetchCockpitFeed(orgId?: string): Promise<CockpitFeed> {
  const query = orgId ? `?organization_id=${encodeURIComponent(orgId)}` : ''
  return apiRequest<CockpitFeed>(`/cockpit/feed${query}`)
}

export function exportCockpitSummaryWord(): Promise<DocumentExportResult> {
  return apiRequest<DocumentExportResult>('/cockpit/reports/summary-word', { method: 'POST' })
}

export function shareCockpit(orgId: string): Promise<CockpitShareResponse> {
  return apiRequest<CockpitShareResponse>(`/cockpit/orgs/${orgId}/share`, { method: 'POST' })
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value)
}

function asString(value: unknown, fallback = ''): string {
  return typeof value === 'string' ? value : fallback
}

function asNullableString(value: unknown): string | null {
  return typeof value === 'string' && value.length > 0 ? value : null
}

function asNumberOrNull(value: unknown): number | null {
  return typeof value === 'number' && Number.isFinite(value) ? value : null
}

function asDirectionStatus(value: unknown): CockpitDirectionStatus {
  if (value === 'ok' || value === 'warning' || value === 'attention' || value === 'no_data') {
    return value
  }
  return 'no_data'
}

function readPublicDirection(raw: unknown): CockpitDirection {
  if (!isRecord(raw)) {
    return { value: null, status: 'no_data', weight: 1 }
  }
  return {
    value: asNumberOrNull(raw.value),
    status: asDirectionStatus(raw.status),
    weight: typeof raw.weight === 'number' && Number.isFinite(raw.weight) ? raw.weight : 1,
    empty_reason: asNullableString(raw.empty_reason) ?? undefined,
  }
}

function readPublicSnapshot(raw: unknown): PublicCockpitSnapshot {
  if (!isRecord(raw) || !isRecord(raw.radar) || !isRecord(raw.feed)) {
    throw new Error('Сервер вернул сводку без радара или ленты.')
  }
  const directions: Record<string, CockpitDirection> = {}
  if (isRecord(raw.radar.directions)) {
    for (const [code, entry] of Object.entries(raw.radar.directions)) {
      directions[code] = readPublicDirection(entry)
    }
  }
  const problems = Array.isArray(raw.radar.problems)
    ? raw.radar.problems.flatMap((item) => {
        if (!isRecord(item)) return []
        return [
          {
            kind: asString(item.kind, 'problem'),
            count: typeof item.count === 'number' ? item.count : 0,
            severity: asString(item.severity, 'medium'),
          },
        ]
      })
    : []
  const events = Array.isArray(raw.feed.events)
    ? raw.feed.events.flatMap((item) => {
        if (!isRecord(item)) return []
        return [{ occurred_at: asString(item.occurred_at), kind: asString(item.kind, 'event') }]
      })
    : []
  return {
    resource_type: asString(raw.resource_type, 'cockpit'),
    expires_at: asNullableString(raw.expires_at),
    organization_id: asString(raw.organization_id),
    organization_name: asString(raw.organization_name, 'Организация'),
    radar: {
      global_index: asNumberOrNull(raw.radar.global_index),
      directions,
      problems,
      weights_note: asNullableString(raw.radar.weights_note) ?? undefined,
    },
    feed: {
      days: typeof raw.feed.days === 'number' ? raw.feed.days : 90,
      events,
      empty_reason: asNullableString(raw.feed.empty_reason) ?? undefined,
    },
  }
}

export function fetchPublicCockpitSnapshot(token: string): Promise<PublicCockpitSnapshot> {
  return apiRequest<unknown>(`/public/cockpit-reports/${token}`, { skipAuth: true }).then(
    readPublicSnapshot,
  )
}