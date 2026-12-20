import type {
  BudgetTk225Comparison,
  DocumentExportResult,
  OtAnnualPlan,
  OtBudgetLine,
  PlanItemStatus,
} from '@/entities/ot-plan/model/types'
import { apiRequest } from '@/shared/api/client'

function orgPrefix(orgId: string): string {
  return `/orgs/${orgId}/ot_plan`
}

export function createAnnualPlan(
  orgId: string,
  body: { title: string; plan_year: number },
): Promise<{ id: string; title: string; plan_year: number; status: string }> {
  return apiRequest(`${orgPrefix(orgId)}/annual`, { method: 'POST', body })
}

export function fetchAnnualPlan(orgId: string, planYear: number): Promise<OtAnnualPlan> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}`)
}

export function collectPlanItems(
  orgId: string,
  planYear: number,
): Promise<{ collected: number }> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/collect`, { method: 'POST' })
}

export function addPlanItem(
  orgId: string,
  planYear: number,
  body: { title: string; source_type?: string; due_date?: string | null },
): Promise<{ id: string; title: string; item_status: PlanItemStatus }> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/items`, { method: 'POST', body })
}

export function patchPlanItem(
  orgId: string,
  itemId: string,
  body: Partial<{
    title: string
    item_status: PlanItemStatus
    due_date: string | null
  }>,
): Promise<{ id: string; title: string; item_status: PlanItemStatus; due_date: string | null }> {
  return apiRequest(`${orgPrefix(orgId)}/items/${itemId}`, { method: 'PATCH', body })
}

export function fetchBudgetLines(orgId: string, planYear: number): Promise<OtBudgetLine[]> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/budget`)
}

export function upsertBudgetLine(
  orgId: string,
  planYear: number,
  body: { category: string; planned_amount_kopecks: number; actual_amount_kopecks: number },
): Promise<OtBudgetLine> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/budget`, { method: 'POST', body })
}

export function compareBudgetTk225(
  orgId: string,
  planYear: number,
  payrollKopecks: number,
): Promise<BudgetTk225Comparison> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/budget/compare-tk225`, {
    method: 'POST',
    body: { payroll_kopecks: payrollKopecks },
  })
}

export function exportOtPlanWord(orgId: string, planYear: number): Promise<DocumentExportResult> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/documents/word`, { method: 'POST' })
}

export function exportOtPlanExcel(orgId: string, planYear: number): Promise<DocumentExportResult> {
  return apiRequest(`${orgPrefix(orgId)}/annual/${planYear}/documents/excel`, { method: 'POST' })
}