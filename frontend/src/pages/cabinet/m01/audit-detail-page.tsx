import { Link, useOutletContext, useParams } from 'react-router-dom'

import type { SubscriptionMe } from '@/entities/subscription'
import {
  checklistOptionLabel,
  formatPenalties,
  useAuditInspection,
} from '@/features/audit-inspection'
import { AuditOfflineSyncPanel, useAuditOfflineSync } from '@/features/audit-offline-sync'
import { ModuleScreenState, queryErrorMessage } from '@/features/module-screen'
import { ROUTES } from '@/shared/config/routes'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { FileUploadField } from '@/shared/ui/file-upload-field'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'

type CabinetOutletContext = {
  subscription?: SubscriptionMe
  orgId: string
}

export function AuditDetailPage() {
  const { orgId: orgIdParam, auditId } = useParams<{ orgId: string; auditId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const {
    auditQuery,
    itemsQuery,
    checklistQuery,
    planQuery,
    planRows,
    setPlanRowTitle,
    addPlanRow,
    removePlanRow,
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
  } = useAuditInspection(orgId, auditId)
  const offline = useAuditOfflineSync(orgId)

  const headerError = auditQuery.error ?? itemsQuery.error
  const loading = auditQuery.isLoading || itemsQuery.isLoading

  if (!auditId) {
    return null
  }

  return (
    <ModuleScreenState
      orgId={orgId}
      title="Проверка"
      isLoading={loading}
      isError={auditQuery.isError}
      error={headerError}
    >
      <div className="flex flex-col gap-2">
        <Button variant="link" className="w-fit px-0" asChild>
          <Link to={ROUTES.cabinetModule(orgId, 'M01')}>← К списку проверок</Link>
        </Button>
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight">{auditQuery.data?.title}</h1>
            <p className="text-sm text-muted-foreground">
              Статус: <Badge variant="secondary">{statusLabel(auditQuery.data?.status)}</Badge>
            </p>
          </div>
          <div className="flex max-w-sm flex-col items-start gap-2">
            <div className="flex flex-wrap gap-2">
              <Button type="button" variant="outline" disabled={word.isPending} onClick={() => word.mutate()}>
                Скачать Word
              </Button>
              <Button type="button" variant="outline" disabled={share.isPending} onClick={() => share.mutate()}>
                Ссылка руководителю
              </Button>
              <Button
                type="button"
                variant="outline"
                disabled={!auditQuery.data || offline.enqueueSnapshot.isPending}
                onClick={() => {
                  if (!auditQuery.data) return
                  offline.enqueueSnapshot.mutate({
                    audit: auditQuery.data,
                    items: itemsQuery.data ?? [],
                  })
                }}
              >
                В очередь синхронизации
              </Button>
            </div>
            <GeneratedFileNote />
          </div>
        </div>
      </div>

      <AuditOfflineSyncPanel orgId={orgId} />

      {!offline.online ? (
        <Alert>
          <AlertTitle>Нет сети</AlertTitle>
          <AlertDescription>
            Новые пункты и смена ответа сохраняются в локальную очередь и отправятся в кабинет, когда
            появится интернет и вы синхронизируете очередь.
          </AlertDescription>
        </Alert>
      ) : null}

      {shareLink ? (
        <Alert>
          <AlertTitle>Публичная ссылка</AlertTitle>
          <AlertDescription className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <span className="flex flex-col gap-1">
              <span className="break-all text-sm">{shareLink}</span>
              {shareExpiresAt ? (
                <span className="text-sm text-muted-foreground">Действует до {shareExpiresAt}</span>
              ) : null}
            </span>
            <Button type="button" size="sm" variant="secondary" onClick={() => void copyShare()}>
              Копировать
            </Button>
          </AlertDescription>
        </Alert>
      ) : null}

      <Tabs defaultValue="items">
        <TabsList>
          <TabsTrigger value="items">Пункты чек-листа</TabsTrigger>
          <TabsTrigger value="remediation">План устранения</TabsTrigger>
        </TabsList>
        <TabsContent value="items" className="flex flex-col gap-4">
          <Card>
            <CardHeader>
              <CardTitle>Добавить пункт</CardTitle>
              <CardDescription>Выберите пункт справочника и отметьте ответ.</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              {uploadPhoto.isError ? (
                <Alert variant="destructive">
                  <AlertDescription>
                    <UserFacingError
                      error={uploadPhoto.error}
                      fallback="Не удалось загрузить фото к пункту."
                    />
                  </AlertDescription>
                </Alert>
              ) : null}
              <div className="flex flex-col gap-2">
                <Label htmlFor="checklist-id">Пункт чек-листа</Label>
                <Select value={newChecklistId || undefined} onValueChange={setNewChecklistId}>
                  <SelectTrigger id="checklist-id" className="h-10 w-full">
                    <SelectValue placeholder="— выберите —" />
                  </SelectTrigger>
                  <SelectContent>
                    {(checklistQuery.data ?? []).map((row) => (
                      <SelectItem key={row.id} value={row.id}>
                        {checklistOptionLabel(row.text)}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="flex flex-col gap-2">
                <Label htmlFor="answer">Ответ</Label>
                <Input
                  id="answer"
                  value={newAnswer}
                  onChange={(event) => setNewAnswer(event.target.value)}
                />
              </div>
              <Button
                type="button"
                disabled={!newChecklistId || addItem.isPending}
                onClick={() => {
                  if (!offline.online && auditQuery.data) {
                    const source = checklistQuery.data?.find((item) => item.id === newChecklistId)
                    offline.enqueueItemChange.mutate({
                      audit: auditQuery.data,
                      items: itemsQuery.data ?? [],
                      checklistItemId: newChecklistId,
                      checklistText: source?.text,
                      answer: newAnswer,
                    })
                    return
                  }
                  addItem.mutate()
                }}
              >
                Добавить пункт
              </Button>
              {checklistQuery.isError ? (
                <p className="text-sm text-destructive">{queryErrorMessage(checklistQuery.error)}</p>
              ) : null}
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Результаты</CardTitle>
            </CardHeader>
            <CardContent>
              {itemsQuery.isError ? (
                <p className="text-sm text-destructive">{queryErrorMessage(itemsQuery.error)}</p>
              ) : (itemsQuery.data?.length ?? 0) === 0 ? (
                <p className="text-sm text-muted-foreground">Пункты ещё не заполнены.</p>
              ) : (
                <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Пункт</TableHead>
                      <TableHead>Ответ</TableHead>
                      <TableHead>Основание</TableHead>
                      <TableHead>Штрафы</TableHead>
                      <TableHead>Фото</TableHead>
                      <TableHead className="text-right">Изменить</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {(itemsQuery.data ?? []).map((row) => {
                      const photos = row.photo_file_ids ?? []
                      return (
                      <TableRow key={row.id}>
                        <TableCell>
                          {row.checklist_text || row.checklist_item_id || 'Пункт без формулировки'}
                        </TableCell>
                        <TableCell>{row.answer || '—'}</TableCell>
                        <TableCell>{row.legal_basis || '—'}</TableCell>
                        <TableCell>{formatPenalties(row.penalties)}</TableCell>
                        <TableCell>
                          <div className="flex min-w-40 flex-col gap-2">
                            <span className="text-sm text-muted-foreground">
                              {photos.length > 0 ? `Загружено: ${photos.length}` : 'Фото нет'}
                            </span>
                            {photos.map((fileId, index) => (
                              <Button
                                key={fileId}
                                type="button"
                                size="sm"
                                variant="link"
                                className="h-auto justify-start px-0"
                                onClick={() => void downloadPhoto(fileId)}
                              >
                                Скачать фото {index + 1}
                              </Button>
                            ))}
                            <FileUploadField
                              hideLabel
                              chooseLabel="Добавить фото"
                              changeLabel="Другое фото"
                              accept="image/jpeg,image/png,image/webp,image/heic,image/heif"
                              disabled={uploadPhoto.isPending}
                              buttonSize="sm"
                              resetOnSelect
                              onFileChange={(file) => {
                                if (!file) return
                                uploadPhoto.mutate({ itemId: row.id, file })
                              }}
                            />
                          </div>
                        </TableCell>
                        <TableCell className="text-right">
                          <Button
                            type="button"
                            size="sm"
                            variant="ghost"
                            disabled={patchItem.isPending}
                            onClick={() => {
                              const nextAnswer = row.answer === 'да' ? 'нет' : 'да'
                              if (!offline.online && auditQuery.data) {
                                offline.enqueueItemChange.mutate({
                                  audit: auditQuery.data,
                                  items: itemsQuery.data ?? [],
                                  itemId: row.id,
                                  answer: nextAnswer,
                                })
                                return
                              }
                              patchItem.mutate({
                                itemId: row.id,
                                answer: nextAnswer,
                              })
                            }}
                          >
                            Переключить да/нет
                          </Button>
                        </TableCell>
                      </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
        <TabsContent value="remediation">
          <Card>
            <CardHeader>
              <CardTitle>План устранения нарушений</CardTitle>
              <CardDescription>
                Состояние плана: {statusLabel(planQuery.data?.status)}. Каждая строка — мероприятие. Эти
                названия попадают в отчёт Word.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              {planQuery.isLoading ? (
                <div className="flex flex-col gap-2" role="status" aria-busy="true">
                  <Skeleton className="h-11 w-full rounded-lg" />
                  <Skeleton className="h-11 w-full rounded-lg" />
                  <Skeleton className="h-11 w-4/5 rounded-lg" />
                </div>
              ) : null}
              {planQuery.isError ? (
                <p className="text-sm text-destructive">{queryErrorMessage(planQuery.error)}</p>
              ) : null}
              {planRows.length === 0 && !planQuery.isLoading ? (
                <p className="text-sm text-muted-foreground">Мероприятий пока нет.</p>
              ) : null}
              {planRows.map((row, index) => (
                <div key={row.key} className="flex flex-col gap-2 sm:flex-row">
                  <div className="flex flex-1 flex-col gap-1">
                    <Label htmlFor={`plan-row-${row.key}`}>Мероприятие {index + 1}</Label>
                    <Input
                      id={`plan-row-${row.key}`}
                      value={row.title}
                      onChange={(event) => setPlanRowTitle(row.key, event.target.value)}
                    />
                  </div>
                  <Button
                    type="button"
                    variant="ghost"
                    className="sm:mt-6"
                    onClick={() => removePlanRow(row.key)}
                  >
                    Удалить
                  </Button>
                </div>
              ))}
              <div className="flex flex-wrap gap-2">
                <Button type="button" variant="outline" onClick={addPlanRow}>
                  Добавить мероприятие
                </Button>
                <Button type="button" disabled={savePlan.isPending} onClick={() => savePlan.mutate()}>
                  Сохранить план
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </ModuleScreenState>
  )
}
