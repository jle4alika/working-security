import type { DayCellItem, T13Export, TimesheetGrid } from '@/entities/timesheet/model/types'
import { apiRequest } from '@/shared/api/client'
import { orgApiPath } from '@/shared/lib/org-api-path'

export function fetchTimesheetGrid(
  orgId: string,
  year: number,
  month: number,
): Promise<TimesheetGrid> {
  const qs = new URLSearchParams({ year: String(year), month: String(month) })
  return apiRequest<TimesheetGrid>(orgApiPath(orgId, `timesheet/grid?${qs}`))
}

export function upsertTimesheetCells(
  orgId: string,
  cells: DayCellItem[],
): Promise<{ updated: TimesheetGrid['cells'] }> {
  return apiRequest(orgApiPath(orgId, 'timesheet/cells'), {
    method: 'PUT',
    body: { cells },
  })
}

export function exportT13(
  orgId: string,
  year: number,
  month: number,
  saveFile = true,
): Promise<T13Export> {
  const qs = new URLSearchParams({
    year: String(year),
    month: String(month),
    save_file: String(saveFile),
  })
  return apiRequest<T13Export>(orgApiPath(orgId, `timesheet/export-t13?${qs}`))
}