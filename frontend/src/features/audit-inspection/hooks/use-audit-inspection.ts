import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { toast } from 'sonner'

import {
  createAuditItem,
  fetchAudit,
  fetchAuditChecklist,
  fetchAuditItems,
  fetchRemediationPlan,
  patchAuditItem,
  saveRemediationPlan,
  shareAudit,
  uploadAuditPhoto,
} from '@/entities/audit'
import { formatIsoDate } from '@/features/audit-inspection/lib/display'
import { auditQueryKeys } from '@/features/audit-inspection/model/query-keys'
import { requestAndDownloadDocument } from '@/shared/api/document-export-api'
import { downloadOrgFile } from '@/shared/api/files-api'
import { orgApiPath } from '@/shared/api/org-path'
import { ROUTES } from '@/shared/config/routes'

function sharePageUrl(publicUrl: string): string | null {
  if (!publicUrl.trim()) return null
  const parts = publicUrl.split('/').filter(Boolean)
  const token = parts[parts.length - 1] ?? ''
  if (!token) return null
  return `${window.location.origin}${ROUTES.publicAudit(token)}`
}

export type RemediationRow = {
  key: string
  title: string
}

let remediationRowSeq = 0

function remediationRow(title: string): RemediationRow {
  remediationRowSeq += 1
  return { key: `plan-${remediationRowSeq}`, title }
}

function rowsFromPayload(payload: Record<string, unknown> | undefined): RemediationRow[] {
  const raw = payload?.items ?? payload?.steps
  if (!Array.isArray(raw)) return []
  return raw.map((item) => {
    if (typeof item === 'string') return remediationRow(item)
    if (item && typeof item === 'object') {
      const record = item as Record<string, unknown>
      const title = record.title ?? record.text ?? record.description ?? ''
      return remediationRow(typeof title === 'string' ? title : String(title ?? ''))
    }
    return remediationRow('')
  })
}

export function useAuditInspection(orgId: string, auditId: string | undefined) {
  const queryClient = useQueryClient()
  const [planRows, setPlanRows] = useState<RemediationRow[]>([])
  const [planLoadedFor, setPlanLoadedFor] = useState<string | null>(null)
  const [shareLink, setShareLink] = useState<string | null>(null)
  const [shareExpiresAt, setShareExpiresAt] = useState<string | null>(null)
  const [newChecklistId, setNewChecklistId] = useState('')
  const [newAnswer, setNewAnswer] = useState('нет')

  const ready = Boolean(orgId && auditId)
  const detailKey = auditQueryKeys.detail(orgId, auditId ?? '')
  const itemsKey = auditQueryKeys.items(orgId, auditId ?? '')
  const planKey = auditQueryKeys.plan(orgId, auditId ?? '')

  const auditQuery = useQuery({
    queryKey: detailKey,
    queryFn: () => fetchAudit(orgId, auditId!),
    enabled: ready,
  })

  const itemsQuery = useQuery({
    queryKey: itemsKey,
    queryFn: () => fetchAuditItems(orgId, auditId!),
    enabled: ready,
  })

  const checklistQuery = useQuery({
    queryKey: auditQueryKeys.checklist(orgId),
    queryFn: () => fetchAuditChecklist(orgId),
    enabled: Boolean(orgId),
  })

  const planQuery = useQuery({
    queryKey: planKey,
    queryFn: () => fetchRemediationPlan(orgId, auditId!),
    enabled: ready,
  })

  useEffect(() => {
    if (!auditId || !planQuery.data) return
    if (planLoadedFor === auditId) return
    const payload =
      planQuery.data.payload && typeof planQuery.data.payload === 'object'
        ? planQuery.data.payload
        : {}
    setPlanRows(rowsFromPayload(payload))
    setPlanLoadedFor(auditId)
  }, [auditId, planLoadedFor, planQuery.data])

  const savePlan = useMutation({
    mutationFn: () => {
      const existing =
        planQuery.data?.payload && typeof planQuery.data.payload === 'object'
          ? planQuery.data.payload
          : {}
      const rest: Record<string, unknown> = { ...existing }
      delete rest.steps
      const items = planRows
        .map((row) => row.title.trim())
        .filter((title) => title.length > 0)
        .map((title) => ({ title }))
      return saveRemediationPlan(orgId, auditId!, {
        status: planQuery.data?.status || 'draft',
        payload: { ...rest, items },
      })
    },
    onSuccess: () => {
      toast.success('План устранения сохранён')
      void queryClient.invalidateQueries({ queryKey: planKey })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const addItem = useMutation({
    mutationFn: () => {
      const source = checklistQuery.data?.find((item) => item.id === newChecklistId)
      const penalties = source?.penalties
      return createAuditItem(orgId, auditId!, {
        checklist_item_id: newChecklistId || undefined,
        answer: newAnswer,
        ...(penalties && Object.keys(penalties).length > 0 ? { penalties } : {}),
      })
    },
    onSuccess: () => {
      toast.success('Пункт добавлен')
      void queryClient.invalidateQueries({ queryKey: itemsKey })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const patchItem = useMutation({
    mutationFn: (vars: { itemId: string; answer: string }) =>
      patchAuditItem(orgId, auditId!, vars.itemId, { answer: vars.answer }),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: itemsKey }),
    onError: (err: Error) => toast.error(err.message),
  })

  const share = useMutation({
    mutationFn: () => shareAudit(orgId, auditId!),
    onSuccess: (data) => {
      const publicUrl = typeof data?.public_url === 'string' ? data.public_url : ''
      const pageUrl = sharePageUrl(publicUrl)
      if (!pageUrl) {
        toast.error('Сервер не вернул ссылку для руководителя.')
        return
      }
      setShareLink(pageUrl)
      setShareExpiresAt(formatIsoDate(data?.expires_at))
      toast.success('Ссылка для руководителя создана')
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const uploadPhoto = useMutation({
    mutationFn: (vars: { itemId: string; file: File }) =>
      uploadAuditPhoto(orgId, auditId!, vars.file, vars.itemId),
    onSuccess: () => {
      toast.success('Фото загружено')
      void queryClient.invalidateQueries({ queryKey: itemsKey })
    },
    onError: (err: Error) => toast.error(err.message),
  })

  const downloadPhoto = async (fileId: string) => {
    try {
      await downloadOrgFile(orgId, fileId, 'фото-аудита')
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Не удалось скачать фото')
    }
  }

  const word = useMutation({
    mutationFn: () =>
      requestAndDownloadDocument(
        orgId,
        orgApiPath(orgId, `audits/${auditId}/documents/word`),
        `проверка-${auditId}.docx`,
      ),
    onSuccess: () => toast.success('Отчёт Word скачан'),
    onError: (err: Error) => toast.error(err.message),
  })

  const copyShare = async () => {
    if (!shareLink) return
    await navigator.clipboard.writeText(shareLink)
    toast.success('Ссылка скопирована')
  }

  return {
    auditQuery,
    itemsQuery,
    checklistQuery,
    planQuery,
    planRows,
    setPlanRowTitle: (key: string, title: string) => {
      setPlanRows((rows) => rows.map((row) => (row.key === key ? { ...row, title } : row)))
    },
    addPlanRow: () => setPlanRows((rows) => [...rows, remediationRow('')]),
    removePlanRow: (key: string) => setPlanRows((rows) => rows.filter((row) => row.key !== key)),
    savePlan,
    addItem,
    patchItem,
    share,
    word,
    uploadPhoto,
    downloadPhoto,
    shareLink,
    shareExpiresAt,
    copyShare,
    newChecklistId,
    setNewChecklistId,
    newAnswer,
    setNewAnswer,
  }
}
