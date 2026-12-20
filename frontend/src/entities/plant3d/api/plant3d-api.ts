import type { ModuleItem, ModuleItemCreate } from '@/shared/model/module-item'
import { apiRequest } from '@/shared/api/client'
import { requestAndDownloadDocument } from '@/shared/api/file-download'
import { orgApiPath } from '@/shared/api/org-path'

export type PlantLayerCatalogEntry = {
  code: string
  title: string
  source_module: string
}

export async function fetchPlantLayerCatalog(orgId: string): Promise<PlantLayerCatalogEntry[]> {
  const data = await apiRequest<{ layers?: PlantLayerCatalogEntry[] }>(
    `/orgs/${orgId}/plant3d/layers/catalog`,
  )
  return Array.isArray(data?.layers) ? data.layers : []
}

export async function fetchPlantSites(orgId: string): Promise<ModuleItem[]> {
  return apiRequest<ModuleItem[]>(`/orgs/${orgId}/plant3d`)
}

export async function createPlantSite(orgId: string, body: ModuleItemCreate): Promise<ModuleItem> {
  return apiRequest<ModuleItem>(`/orgs/${orgId}/plant3d`, { method: 'POST', body })
}

export async function fetchPlantSiteLayers(
  orgId: string,
  siteId: string,
): Promise<{
  site_id: string
  title: string
  layout: Record<string, unknown>
  layers: Record<string, unknown[]>
}> {
  return apiRequest(`/orgs/${orgId}/plant3d/${siteId}/layers`)
}

export function downloadPlantSiteWord(orgId: string, siteId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `plant3d/${siteId}/documents/word`),
    { method: 'POST' },
    `plant3d-${siteId}.docx`,
  ).then(() => undefined)
}

export function downloadPlantSiteExcel(orgId: string, siteId: string): Promise<void> {
  return requestAndDownloadDocument(
    orgApiPath(orgId, `plant3d/${siteId}/documents/excel`),
    { method: 'POST' },
    `plant3d-${siteId}.xlsx`,
  ).then(() => undefined)
}