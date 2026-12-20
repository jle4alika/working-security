import { useState } from 'react'

import { useAuditOfflineSync } from '@/features/audit-offline-sync/hooks/use-audit-offline-sync'
import {
  queueStatusLabel,
  skipReasonLabel,
} from '@/features/audit-offline-sync/lib/status-label'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

type Props = {
  orgId: string
}

export function AuditOfflineSyncPanel({ orgId }: Props) {
  const {
    online,
    draftsQuery,
    checklistQuery,
    lastResult,
    pendingCount,
    createDraft,
    addItemToDraft,
    removeDraft,
    syncNow,
  } = useAuditOfflineSync(orgId)
  const [title, setTitle] = useState('')
  const [openClientId, setOpenClientId] = useState<string | null>(null)
  const [checklistId, setChecklistId] = useState('')
  const [answer, setAnswer] = useState('нет')

  const drafts = draftsQuery.data ?? []

  return (
    <Card>
      <CardHeader>
        <CardTitle>Офлайн-очередь проверок</CardTitle>
        <CardDescription>
          Черновики хранятся в IndexedDB и уходят на сервер через POST …/audits/sync.
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={online ? 'secondary' : 'destructive'}>
            {online ? 'Сеть есть' : 'Нет сети'}
          </Badge>
          <Badge variant="outline">В очереди: {pendingCount}</Badge>
          <Button
            type="button"
            disabled={!online || pendingCount === 0 || syncNow.isPending}
            onClick={() => syncNow.mutate()}
          >
            Синхронизировать
          </Button>
        </div>

        {!online ? (
          <Alert>
            <AlertTitle>Работа без сети</AlertTitle>
            <AlertDescription>
              Сохраняйте черновики локально. Когда сеть появится, очередь отправится на сервер.
            </AlertDescription>
          </Alert>
        ) : null}

        {lastResult ? (
          <Alert>
            <AlertTitle>Результат синхронизации</AlertTitle>
            <AlertDescription className="flex flex-col gap-1">
              <span>Принято сервером: {lastResult.synced_count}</span>
              {lastResult.skipped.length === 0 ? (
                <span>Пропущенных записей нет.</span>
              ) : (
                lastResult.skipped.map((row) => (
                  <span key={`${row.client_id}-${row.server_id}`}>
                    {row.client_id}: {skipReasonLabel(row.reason)}
                  </span>
                ))
              )}
            </AlertDescription>
          </Alert>
        ) : null}

        <div className="flex flex-col gap-2 sm:flex-row">
          <div className="flex flex-1 flex-col gap-1">
            <Label htmlFor="offline-draft-title">Название черновика</Label>
            <Input
              id="offline-draft-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Обход без сети"
            />
          </div>
          <Button
            type="button"
            className="sm:mt-6"
            disabled={!title.trim() || createDraft.isPending}
            onClick={() =>
              createDraft.mutate(title, {
                onSuccess: () => setTitle(''),
              })
            }
          >
            Сохранить черновик
          </Button>
        </div>

        {draftsQuery.isError ? (
          <p className="text-sm text-destructive">
            {draftsQuery.error instanceof Error
              ? draftsQuery.error.message
              : 'Не удалось прочитать очередь'}
          </p>
        ) : null}

        {drafts.length === 0 ? (
          <p className="text-sm text-muted-foreground">Локальных черновиков пока нет.</p>
        ) : (
          <ul className="flex flex-col gap-3">
            {drafts.map((draft) => (
              <li key={draft.id} className="rounded-lg border p-3">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <p className="font-medium">{draft.title}</p>
                    <p className="text-sm text-muted-foreground">
                      Пунктов: {draft.item_results.length}
                      {draft.server_id ? ` · сервер ${draft.server_id}` : ''}
                    </p>
                    <Badge
                      className="mt-2"
                      variant={
                        draft.queue_status === 'skipped' || draft.queue_status === 'error'
                          ? 'destructive'
                          : 'secondary'
                      }
                    >
                      {queueStatusLabel(draft.queue_status, draft.skip_reason)}
                    </Badge>
                    {draft.queue_status === 'skipped' && draft.skip_reason ? (
                      <p className="mt-1 text-sm text-muted-foreground">
                        {skipReasonLabel(draft.skip_reason)}
                      </p>
                    ) : null}
                    {draft.last_error ? (
                      <p className="mt-1 text-sm text-destructive">{draft.last_error}</p>
                    ) : null}
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        setOpenClientId((current) =>
                          current === draft.client_id ? null : draft.client_id,
                        )
                      }
                    >
                      Пункты
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="ghost"
                      onClick={() => removeDraft.mutate(draft.client_id)}
                    >
                      Убрать
                    </Button>
                  </div>
                </div>
                {openClientId === draft.client_id ? (
                  <div className="mt-3 flex flex-col gap-2">
                    {draft.item_results.length === 0 ? (
                      <p className="text-sm text-muted-foreground">Пункты ещё не заполнены.</p>
                    ) : (
                      <ul className="text-sm">
                        {draft.item_results.map((item) => (
                          <li key={item.client_id}>
                            {item.checklist_text || item.checklist_item_id || 'Пункт'}: {item.answer}
                          </li>
                        ))}
                      </ul>
                    )}
                    <div className="flex flex-col gap-2">
                      <Label htmlFor={`draft-item-${draft.client_id}`}>Пункт чек-листа</Label>
                      <select
                        id={`draft-item-${draft.client_id}`}
                        className="border-input bg-background h-10 rounded-lg border px-3 text-sm"
                        value={checklistId}
                        onChange={(event) => setChecklistId(event.target.value)}
                      >
                        <option value="">— выберите —</option>
                        {(checklistQuery.data ?? []).map((row) => (
                          <option key={row.id} value={row.id}>
                            {row.text.trim() || 'Пункт без формулировки'}
                          </option>
                        ))}
                      </select>
                      <Label htmlFor={`draft-answer-${draft.client_id}`}>Ответ</Label>
                      <Input
                        id={`draft-answer-${draft.client_id}`}
                        value={answer}
                        onChange={(event) => setAnswer(event.target.value)}
                      />
                      <Button
                        type="button"
                        size="sm"
                        disabled={!checklistId || addItemToDraft.isPending}
                        onClick={() => {
                          const source = checklistQuery.data?.find((row) => row.id === checklistId)
                          addItemToDraft.mutate(
                            {
                              clientId: draft.client_id,
                              checklistItemId: checklistId,
                              checklistText: source?.text,
                              answer,
                            },
                            {
                              onSuccess: () => setChecklistId(''),
                            },
                          )
                        }}
                      >
                        Добавить пункт в черновик
                      </Button>
                    </div>
                  </div>
                ) : null}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}
