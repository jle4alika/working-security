import { useMutation, useQuery, useQueryClient, type UseQueryOptions } from '@tanstack/react-query'

import {
  createPlantSite,
  downloadPlantSiteExcel,
  downloadPlantSiteWord,
  fetchPlantLayerCatalog,
  fetchPlantSiteLayers,
  fetchPlantSites,
} from '@/entities/plant3d'
import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'
import { toast } from 'sonner'

type UsePlant3dArgs = {
  orgId: string
  selectedSiteId: string | null
  onSiteCreated: () => void
}

function catalogQueryKey(orgId: string) {
  return ['plant3d', orgId, 'catalog'] as const
}

function sitesQueryKey(orgId: string) {
  return ['plant3d', orgId, 'sites'] as const
}

function isModuleForbiddenError(error: unknown): boolean {
  return error instanceof ApiError && error.status === 403
}

function moduleQueryRetry(failureCount: number, error: unknown): boolean {
  if (isModuleForbiddenError(error)) return false
  return failureCount < 2
}

function useModuleScopedQuery<T>(options: UseQueryOptions<T, Error>) {
  const query = useQuery({ retry: moduleQueryRetry, ...options })
  return { ...query, moduleForbidden: isModuleForbiddenError(query.error) }
}

export function usePlant3d({ orgId, selectedSiteId, onSiteCreated }: UsePlant3dArgs) {
  const queryClient = useQueryClient()

  const catalogQuery = useModuleScopedQuery({
    queryKey: catalogQueryKey(orgId),
    queryFn: () => fetchPlantLayerCatalog(orgId),
  })

  const sitesQuery = useModuleScopedQuery({
    queryKey: sitesQueryKey(orgId),
    queryFn: () => fetchPlantSites(orgId),
  })

  const moduleForbidden = catalogQuery.moduleForbidden || sitesQuery.moduleForbidden
  const isLoading = catalogQuery.isLoading || sitesQuery.isLoading

  const layersPreviewQuery = useModuleScopedQuery({
    queryKey: ['plant3d', orgId, 'site-layers', selectedSiteId],
    queryFn: () => fetchPlantSiteLayers(orgId, selectedSiteId!),
    enabled: Boolean(selectedSiteId) && !moduleForbidden,
  })

  const createSite = useMutation({
    mutationFn: (title: string) => createPlantSite(orgId, { title, status: 'active', payload: {} }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: sitesQueryKey(orgId) })
      onSiteCreated()
    },
  })

  const wordMutation = useMutation({
    mutationFn: (siteId: string) => downloadPlantSiteWord(orgId, siteId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (siteId: string) => downloadPlantSiteExcel(orgId, siteId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return {
    catalogQuery,
    sitesQuery,
    layersPreviewQuery,
    moduleForbidden,
    isLoading,
    createSite,
    wordMutation,
    excelMutation,
  }
}
