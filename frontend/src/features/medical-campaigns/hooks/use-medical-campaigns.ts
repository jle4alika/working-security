import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import {
  activateMedicalCampaign,
  closeMedicalCampaign,
  createMedicalCampaign,
  downloadMedicalCampaignExcel,
  downloadMedicalCampaignWord,
  fetchEligibleEmployees,
  fetchMedicalCampaigns,
  patchMedicalCampaign,
} from '@/entities/medical'
import { readableError } from '@/shared/lib/ru-labels'

const m08Keys = {
  campaigns: (orgId: string) => ['m08', orgId, 'medical'] as const,
  eligible: (orgId: string, campaignId: string) =>
    ['m08', orgId, 'eligible', campaignId] as const,
}

type UseMedicalCampaignsArgs = {
  orgId: string
  title: string
  year: string
  previewCampaignId: string | null
  setTitle: (value: string) => void
}

export function useMedicalCampaigns({
  orgId,
  title,
  year,
  previewCampaignId,
  setTitle,
}: UseMedicalCampaignsArgs) {
  const queryClient = useQueryClient()

  const campaignsQuery = useQuery({
    queryKey: m08Keys.campaigns(orgId),
    queryFn: () => fetchMedicalCampaigns(orgId),
  })

  const eligibleQuery = useQuery({
    queryKey: m08Keys.eligible(orgId, previewCampaignId ?? ''),
    queryFn: () => fetchEligibleEmployees(orgId, previewCampaignId!),
    enabled: Boolean(previewCampaignId),
  })

  const createMutation = useMutation({
    mutationFn: () => {
      const campaignYear = Number(year)
      if (!Number.isInteger(campaignYear) || campaignYear < 2000 || campaignYear > 2100) {
        return Promise.reject(new Error('Укажите год кампании от 2000 до 2100.'))
      }
      return createMedicalCampaign(orgId, {
        title: title.trim(),
        payload: { campaign_kind: 'periodic', campaign_year: campaignYear },
      })
    },
    onSuccess: () => {
      toast.success('Кампания создана')
      setTitle('')
      void queryClient.invalidateQueries({ queryKey: m08Keys.campaigns(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const patchYearMutation = useMutation({
    mutationFn: ({ id, campaign_year }: { id: string; campaign_year: number }) =>
      patchMedicalCampaign(orgId, id, { campaign_year }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: m08Keys.campaigns(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const activateMutation = useMutation({
    mutationFn: (id: string) => activateMedicalCampaign(orgId, id),
    onSuccess: () => {
      toast.success('Кампания активирована')
      void queryClient.invalidateQueries({ queryKey: m08Keys.campaigns(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const closeMutation = useMutation({
    mutationFn: (id: string) => closeMedicalCampaign(orgId, id),
    onSuccess: () => {
      toast.success('Кампания закрыта')
      void queryClient.invalidateQueries({ queryKey: m08Keys.campaigns(orgId) })
    },
    onError: (e: Error) => toast.error(e.message),
  })

  const wordMutation = useMutation({
    mutationFn: (campaignId: string) => downloadMedicalCampaignWord(orgId, campaignId),
    onSuccess: () => toast.success('Документ готов'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать документ.')),
  })

  const excelMutation = useMutation({
    mutationFn: (campaignId: string) => downloadMedicalCampaignExcel(orgId, campaignId),
    onSuccess: () => toast.success('Таблица готова'),
    onError: (error: Error) =>
      toast.error(readableError(error, 'Не удалось скачать таблицу.')),
  })

  return {
    campaignsQuery,
    eligibleQuery,
    createMutation,
    patchYearMutation,
    activateMutation,
    closeMutation,
    wordMutation,
    excelMutation,
    year,
  }
}
