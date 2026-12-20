import type {
  DocumentExportResult,
  SfrCalculationMode,
  SfrCase,
  SfrCaseListItem,
  SfrCaseSummary,
  SfrTransfer,
} from '@/entities/sfr/model/types'
import { apiRequest } from '@/shared/api/client'

function orgPrefix(orgId: string): string {
  return `/orgs/${orgId}/sfr`
}

export function listSfrCases(orgId: string): Promise<SfrCaseListItem[]> {
  return apiRequest(`${orgPrefix(orgId)}`)
}

export function createSfrCase(
  orgId: string,
  body: {
    title: string
    fiscal_year: number
    calculation_mode: SfrCalculationMode
    payroll_fund_kopecks: number
  },
): Promise<SfrCase> {
  return apiRequest(`${orgPrefix(orgId)}`, { method: 'POST', body })
}

export function patchSfrCase(
  orgId: string,
  caseId: string,
  body: Partial<{
    title: string
    calculation_mode: SfrCalculationMode
    payroll_fund_kopecks: number
  }>,
): Promise<SfrCase> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}`, { method: 'PATCH', body })
}

export function fetchSfrCalculation(orgId: string, caseId: string): Promise<SfrCaseSummary> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}/calculation`)
}

export function listSfrTransfers(orgId: string, caseId: string): Promise<SfrTransfer[]> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}/transfers`)
}

export function addSfrTransfer(
  orgId: string,
  caseId: string,
  body: {
    source_module: string
    amount_kopecks: number
    note?: string
  },
): Promise<{ id: string; amount_kopecks: number; calculation: SfrCaseSummary }> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}/transfers`, { method: 'POST', body })
}

export function exportSfrWord(orgId: string, caseId: string): Promise<DocumentExportResult> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}/documents/word`, { method: 'POST' })
}

export function exportSfrExcel(orgId: string, caseId: string): Promise<DocumentExportResult> {
  return apiRequest(`${orgPrefix(orgId)}/${caseId}/documents/excel`, { method: 'POST' })
}