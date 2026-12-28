import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef, useState } from 'react'
import { toast } from 'sonner'

import {
  fetchAuditChecklist,
  syncAudits,
  type AuditItemResult,
  type AuditListItem,
} from '@/entities/audit'
import { useOnlineStatus } from '@/features/audit-offline-sync/hooks/use-online-status'
import { readableError } from '@/shared/lib/ru-labels'
import {
  clientIdForServer,
  deleteDraft,
  draftRecordId,
  draftsPendingSync,
  getDraft,
  listDrafts,
  newClientId,
  nowIso,
  putDraft,
  rememberServerClientId,
  toSyncItems,
  upsertDraftItem,
} from '@/features/audit-offline-sync/lib/queue'
import type {
  AuditDraftItem,
  AuditOfflineDraft,
  AuditSyncUiResult,
} from '@/features/audit-offline-sync/model/types'

function draftsQueryKey(orgId: string) {
  return ['audit-offline', orgId] as const
}

export function useAuditOfflineSync(orgId: string) {
  const queryClient = useQueryClient()
  const online = useOnlineStatus()
  const [lastResult, setLastResult] = useState<AuditSyncUiResult | null>(null)
  const wasOnline = useRef(online)

  const draftsQuery = useQuery({
    queryKey: draftsQueryKey(orgId),
    queryFn: () => listDrafts(orgId),
    enabled: Boolean(orgId),
  })

  const checklistQuery = useQuery({
    queryKey: ['audit-offline-checklist', orgId],
    queryFn: () => fetchAuditChecklist(orgId),
    enabled: Boolean(orgId) && online,
  })

  const invalidateDrafts = () =>
    queryClient.invalidateQueries({ queryKey: draftsQueryKey(orgId) })

  const persist = async (draft: AuditOfflineDraft) => {
    await putDraft(draft)
    await invalidateDrafts()
  }

  const createDraft = useMutation({
    mutationFn: async (title: string) => {
      const client_id = newClientId()
      const draft: AuditOfflineDraft = {
        id: draftRecordId(orgId, client_id),
        orgId,
        client_id,
        title: title.trim() || 'Офлайн проверка',
        status: 'draft',
        updated_at: nowIso(),
        item_results: [],
        queue_status: 'queued',
      }
      await persist(draft)
      return draft
    },
    onSuccess: () => toast.success('Черновик сохранён в очередь'),
    onError: (err: Error) => toast.error(err.message),
  })

  const enqueueSnapshot = useMutation({
    mutationFn: async (input: { audit: AuditListItem; items: AuditItemResult[] }) => {
      const existingClientId = await clientIdForServer(orgId, input.audit.id)
      const client_id = existingClientId ?? newClientId()
      await rememberServerClientId(orgId, input.audit.id, client_id)
      const previous = await getDraft(orgId, client_id)
      const stamp = nowIso()
      const item_results: AuditDraftItem[] = input.items.map((item) => ({
        client_id: item.id,
        checklist_item_id: item.checklist_item_id ?? undefined,
        checklist_text: item.checklist_text ?? undefined,
        answer: item.answer,
        legal_basis: item.legal_basis,
        penalties: item.penalties,
        photo_file_ids: item.photo_file_ids,
        updated_at: item.updated_at || stamp,
      }))
      const draft: AuditOfflineDraft = {
        id: draftRecordId(orgId, client_id),
        orgId,
        client_id,
        server_id: previous?.server_id ?? input.audit.id,
        title: input.audit.title,
        status: input.audit.status || 'draft',
        updated_at: stamp,
        item_results,
        queue_status: 'queued',
      }
      await persist(draft)
      return draft
    },
    onSuccess: () => toast.success('Снимок проверки поставлен в очередь'),
    onError: (err: Error) => toast.error(err.message),
  })

  const addItemToDraft = useMutation({
    mutationFn: async (input: {
      clientId: string
      checklistItemId: string
      checklistText?: string
      answer: string
    }) => {
      const draft = await getDraft(orgId, input.clientId)
      if (!draft) throw new Error('Черновик не найден в очереди')
      const stamp = nowIso()
      const nextItem: AuditDraftItem = {
        client_id: newClientId(),
        checklist_item_id: input.checklistItemId,
        checklist_text: input.checklistText,
        answer: input.answer,
        updated_at: stamp,
      }
      await persist({
        ...draft,
        item_results: upsertDraftItem(draft.item_results, nextItem),
        updated_at: stamp,
        queue_status: 'queued',
        skip_reason: undefined,
        last_error: undefined,
      })
    },
    onSuccess: () => toast.success('Пункт добавлен в черновик'),
    onError: (err: Error) => toast.error(err.message),
  })

  const enqueueItemChange = useMutation({
    mutationFn: async (input: {
      audit: AuditListItem
      items: AuditItemResult[]
      checklistItemId?: string
      checklistText?: string
      itemId?: string
      answer: string
    }) => {
      const existingClientId = await clientIdForServer(orgId, input.audit.id)
      const client_id = existingClientId ?? newClientId()
      await rememberServerClientId(orgId, input.audit.id, client_id)
      const previous = await getDraft(orgId, client_id)
      const stamp = nowIso()
      const baseItems: AuditDraftItem[] =
        previous?.item_results ??
        input.items.map((item) => ({
          client_id: item.id,
          checklist_item_id: item.checklist_item_id ?? undefined,
          checklist_text: item.checklist_text ?? undefined,
          answer: item.answer,
          legal_basis: item.legal_basis,
          penalties: item.penalties,
          photo_file_ids: item.photo_file_ids,
          updated_at: item.updated_at || stamp,
        }))
      let item_results = baseItems
      if (input.itemId) {
        item_results = baseItems.map((item) =>
          item.client_id === input.itemId
            ? { ...item, answer: input.answer, updated_at: stamp }
            : item,
        )
      } else if (input.checklistItemId) {
        item_results = upsertDraftItem(baseItems, {
          client_id: newClientId(),
          checklist_item_id: input.checklistItemId,
          checklist_text: input.checklistText,
          answer: input.answer,
          updated_at: stamp,
        })
      }
      await persist({
        id: draftRecordId(orgId, client_id),
        orgId,
        client_id,
        server_id: previous?.server_id ?? input.audit.id,
        title: input.audit.title,
        status: input.audit.status || 'draft',
        updated_at: stamp,
        item_results,
        queue_status: 'queued',
      })
    },
    onSuccess: () => toast.success('Изменение сохранено в очередь'),
    onError: (err: Error) => toast.error(err.message),
  })

  const removeDraft = useMutation({
    mutationFn: async (clientId: string) => {
      await deleteDraft(orgId, clientId)
      await invalidateDrafts()
    },
    onSuccess: () => toast.success('Черновик убран из очереди'),
    onError: (err: Error) => toast.error(err.message),
  })

  const syncNow = useMutation({
    mutationFn: async () => {
      const drafts = await listDrafts(orgId)
      const pending = draftsPendingSync(drafts)
      for (const draft of pending) {
        await putDraft({ ...draft, queue_status: 'syncing', last_error: undefined })
      }
      await invalidateDrafts()
      const response = await syncAudits(orgId, toSyncItems(pending))
      const syncedByClient = new Map(
        response.synced
          .filter((row) => row.client_id)
          .map((row) => [row.client_id as string, row]),
      )
      const skippedByClient = new Map(response.skipped.map((row) => [row.client_id, row]))
      for (const draft of pending) {
        const synced = syncedByClient.get(draft.client_id)
        const skipped = skippedByClient.get(draft.client_id)
        if (synced) {
          await rememberServerClientId(orgId, synced.server_id, draft.client_id)
          await putDraft({
            ...draft,
            server_id: synced.server_id,
            queue_status: 'synced',
            last_action: synced.action,
            skip_reason: undefined,
            last_error: undefined,
          })
          continue
        }
        if (skipped) {
          await putDraft({
            ...draft,
            server_id: skipped.server_id || draft.server_id,
            queue_status: 'skipped',
            skip_reason: skipped.reason,
            last_error: undefined,
          })
          continue
        }
        await putDraft({
          ...draft,
          queue_status: 'error',
          last_error: 'Сервер не вернул статус по этому черновику',
        })
      }
      await invalidateDrafts()
      return response
    },
    onSuccess: (response) => {
      setLastResult({
        synced_count: response.synced_count,
        skipped: response.skipped,
      })
      void queryClient.invalidateQueries({ queryKey: ['audit', 'list', orgId] })
      if (response.skipped.length > 0) {
        toast.message(
          `Синхронизировано: ${response.synced_count}. Пропущено: ${response.skipped.length}`,
        )
        return
      }
      toast.success(`Синхронизировано записей: ${response.synced_count}`)
    },
    onError: async (err: Error) => {
      const drafts = await listDrafts(orgId)
      for (const draft of drafts) {
        if (draft.queue_status === 'syncing') {
          await putDraft({ ...draft, queue_status: 'error', last_error: err.message })
        }
      }
      await invalidateDrafts()
      toast.error(
        readableError(err, 'Не удалось отправить черновики в кабинет. Проверьте интернет и повторите.'),
      )
    },
  })

  useEffect(() => {
    const reconnected = online && !wasOnline.current
    wasOnline.current = online
    if (!reconnected || !orgId || syncNow.isPending) return
    const pending = draftsPendingSync(draftsQuery.data ?? [])
    if (pending.some((draft) => draft.queue_status === 'queued' || draft.queue_status === 'error')) {
      syncNow.mutate()
    }
  }, [online, orgId, draftsQuery.data, syncNow])

  return {
    online,
    draftsQuery,
    checklistQuery,
    lastResult,
    pendingCount: draftsPendingSync(draftsQuery.data ?? []).length,
    createDraft,
    enqueueSnapshot,
    addItemToDraft,
    enqueueItemChange,
    removeDraft,
    syncNow,
  }
}
