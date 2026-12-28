import { useState } from 'react'
import { toast } from 'sonner'

import type { ChecklistItem } from '@/entities/admin'
import { useAdminChecklist } from '@/features/admin/hooks/use-admin-checklist'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { WriteForbiddenAlert } from '@/features/admin/ui/write-forbidden-alert'
import { ApiError } from '@/shared/api/client'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { FilePicker } from '@/shared/ui/file-picker'
import { Input } from '@/shared/ui/input'
import { Textarea } from '@/shared/ui/textarea'
import { EmptyStateCard, ListSkeletonCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

const PENALTY_FIELDS = [
  { key: 'dl', label: 'Должностное лицо' },
  { key: 'ip', label: 'ИП' },
  { key: 'ul', label: 'Юридическое лицо' },
] as const

function penaltyAmount(penalties: Record<string, unknown> | undefined, key: string): string {
  const amount = penalties?.[key]
  return typeof amount === 'number' && Number.isFinite(amount) ? String(amount) : ''
}

function penaltySummary(penalties: ChecklistItem['penalties'] | undefined): string {
  if (!penalties) return '—'
  const parts = PENALTY_FIELDS.flatMap(({ key, label }) => {
    const amount = penalties[key]
    return typeof amount === 'number' && Number.isFinite(amount) ? [`${label}: ${amount}`] : []
  })
  return parts.length > 0 ? parts.join(', ') : '—'
}

export function AdminChecklistPage() {
  const [editionId, setEditionId] = useState('')
  const [industryBlock, setIndustryBlock] = useState('')
  const [applied, setApplied] = useState({ editionId: '', industryBlock: '' })
  const [selected, setSelected] = useState<ChecklistItem | null>(null)
  const [draft, setDraft] = useState<Record<string, string>>({})
  const [forbidden, setForbidden] = useState(false)
  const [createText, setCreateText] = useState('')
  const [createEditionId, setCreateEditionId] = useState('')
  const [createIndustry, setCreateIndustry] = useState('')
  const [importEditionId, setImportEditionId] = useState('')
  const { data: user } = useCurrentUser()
  const canWrite = Boolean(user?.is_superuser)

  const query = useAdminChecklist({
    editionId: applied.editionId,
    industryBlock: applied.industryBlock,
  })

  if (query.isLoading) {
    return <ListSkeletonCard title="Справочник пунктов чек-листа" rows={6} />
  }

  if (query.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Ошибка загрузки чек-листа</AlertTitle>
        <AlertDescription>
          <UserFacingError error={query.error} fallback="Не удалось загрузить чек-лист. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  const items = query.data ?? []

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Чек-лист аудита (М01)</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Справочник пунктов, отраслевых блоков и штрафов. Менять его может только администратор платформы.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Фильтры справочника</CardTitle>
          <CardDescription>Ограничьте список редакцией или отраслевым блоком.</CardDescription>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-col gap-4"
            onSubmit={(event) => {
              event.preventDefault()
              setApplied({ editionId: editionId.trim(), industryBlock: industryBlock.trim() })
            }}
          >
            <FieldGroup className="grid gap-4 md:grid-cols-2">
              <Field>
                <FieldLabel htmlFor="cl-edition">ID редакции</FieldLabel>
                <Input
                  id="cl-edition"
                  value={editionId}
                  onChange={(event) => setEditionId(event.target.value)}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="cl-industry">Отраслевой блок</FieldLabel>
                <Input
                  id="cl-industry"
                  value={industryBlock}
                  onChange={(event) => setIndustryBlock(event.target.value)}
                />
              </Field>
            </FieldGroup>
            <Button type="submit" className="w-fit">
              Фильтровать
            </Button>
          </form>
        </CardContent>
      </Card>

      {canWrite ? (
        <Card>
          <CardHeader>
            <CardTitle>Новый пункт</CardTitle>
            <CardDescription>Создание доступно только суперпользователю.</CardDescription>
          </CardHeader>
          <CardContent>
            <form
              className="flex flex-col gap-4"
              onSubmit={(event) => {
                event.preventDefault()
                const text = createText.trim()
                if (!text) {
                  toast.error('Укажите текст пункта')
                  return
                }
                setForbidden(false)
                query.create.mutate(
                  {
                    text,
                    edition_id: createEditionId.trim() || null,
                    industry_block: createIndustry.trim(),
                  },
                  {
                    onSuccess: () => {
                      setCreateText('')
                      setCreateEditionId('')
                      setCreateIndustry('')
                    },
                    onError: (error) => {
                      if (error instanceof ApiError && error.status === 403) setForbidden(true)
                    },
                  },
                )
              }}
            >
              <Field>
                <FieldLabel htmlFor="cl-create-text">Текст пункта</FieldLabel>
                <Textarea
                  id="cl-create-text"
                  required
                  value={createText}
                  onChange={(event) => setCreateText(event.target.value)}
                />
              </Field>
              <FieldGroup className="grid gap-4 md:grid-cols-2">
                <Field>
                  <FieldLabel htmlFor="cl-create-edition">ID редакции</FieldLabel>
                  <Input
                    id="cl-create-edition"
                    value={createEditionId}
                    onChange={(event) => setCreateEditionId(event.target.value)}
                  />
                </Field>
                <Field>
                  <FieldLabel htmlFor="cl-create-industry">Отраслевой блок</FieldLabel>
                  <Input
                    id="cl-create-industry"
                    value={createIndustry}
                    onChange={(event) => setCreateIndustry(event.target.value)}
                  />
                </Field>
              </FieldGroup>
              {forbidden ? <WriteForbiddenAlert /> : null}
              <Button type="submit" className="w-fit" disabled={query.create.isPending}>
                Добавить пункт
              </Button>
            </form>
          </CardContent>
        </Card>
      ) : (
        <WriteForbiddenAlert />
      )}

      {canWrite ? (
        <Card>
          <CardHeader>
            <CardTitle>Импорт из файла</CardTitle>
            <CardDescription>
              Загрузите таблицу пунктов (формат JSON или CSV). Нормативный корпус приложения А
              сюда не подставляется — только файл оператора.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <Field>
              <FieldLabel htmlFor="cl-import-edition">ID редакции по умолчанию</FieldLabel>
              <Input
                id="cl-import-edition"
                value={importEditionId}
                onChange={(event) => setImportEditionId(event.target.value)}
              />
            </Field>
            <FilePicker
              accept=".json,.csv,application/json,text/csv"
              buttonLabel="Загрузить файл"
              emptyHint="JSON или CSV"
              disabled={query.importFile.isPending}
              resetOnSelect
              onFileChange={(file) => {
                if (!file) return
                setForbidden(false)
                query.importFile.mutate(
                  { file, defaultEditionId: importEditionId },
                  {
                    onError: (error) => {
                      if (error instanceof ApiError && error.status === 403) setForbidden(true)
                    },
                  },
                )
              }}
            />
            {forbidden ? <WriteForbiddenAlert /> : null}
          </CardContent>
        </Card>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle>Пункты чек-листа</CardTitle>
          <CardDescription>Найдено пунктов: {items.length}</CardDescription>
        </CardHeader>
        <CardContent>
          {items.length === 0 ? (
            <EmptyStateCard title="Пунктов нет" description="Попробуйте изменить фильтры справочника." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Текст</TableHead>
                  <TableHead>Блок</TableHead>
                  <TableHead>Редакция</TableHead>
                  <TableHead>Штрафы</TableHead>
                  <TableHead className="text-right">Действие</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {items.slice(0, 200).map((row, index) => (
                  <MotionTableRow key={row.id} index={index}>
                    <TableCell className="max-w-xl text-sm">{row.text}</TableCell>
                    <TableCell className="text-sm">{row.industry_block || '—'}</TableCell>
                    <TableCell className="text-sm">
                      {row.edition
                        ? `${row.edition.code} v${row.edition.version}`
                        : row.edition_id ?? '—'}
                    </TableCell>
                    <TableCell className="text-sm">{penaltySummary(row.penalties)}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          onClick={() => {
                            setSelected(row)
                            setForbidden(false)
                            setDraft({
                              dl: penaltyAmount(row.penalties, 'dl'),
                              ip: penaltyAmount(row.penalties, 'ip'),
                              ul: penaltyAmount(row.penalties, 'ul'),
                            })
                          }}
                        >
                          Штрафы
                        </Button>
                        {canWrite ? (
                          <Button
                            type="button"
                            size="sm"
                            variant="destructive"
                            disabled={query.remove.isPending}
                            onClick={() => {
                              if (!window.confirm('Удалить этот пункт чек-листа?')) return
                              setForbidden(false)
                              query.remove.mutate(row.id, {
                                onSuccess: () => {
                                  if (selected?.id === row.id) setSelected(null)
                                },
                                onError: (error) => {
                                  if (error instanceof ApiError && error.status === 403) {
                                    setForbidden(true)
                                  }
                                },
                              })
                            }}
                          >
                            Удалить
                          </Button>
                        ) : null}
                      </div>
                    </TableCell>
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
      {items.length > 200 ? (
        <p className="text-muted-foreground text-[13px]">Показаны первые 200 из {items.length} пунктов.</p>
      ) : null}

      {selected ? (
        <Card>
          <CardHeader>
            <CardTitle>Штрафы пункта</CardTitle>
            <CardDescription>
              Суммы из справочника попадут в новую проверку М01, когда специалист добавит этот пункт.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <p className="text-sm">{selected.text}</p>
            {forbidden ? <WriteForbiddenAlert /> : null}
            {!canWrite ? <WriteForbiddenAlert /> : null}
            <FieldGroup className="grid gap-4 md:grid-cols-3">
              {PENALTY_FIELDS.map((field) => (
                <Field key={field.key}>
                  <FieldLabel htmlFor={`penalty-${field.key}`}>{field.label}</FieldLabel>
                  <Input
                    id={`penalty-${field.key}`}
                    inputMode="numeric"
                    value={draft[field.key] ?? ''}
                    disabled={!canWrite}
                    onChange={(event) =>
                      setDraft((prev) => ({ ...prev, [field.key]: event.target.value }))
                    }
                  />
                </Field>
              ))}
            </FieldGroup>
            <Button
              type="button"
              className="w-fit"
              disabled={!canWrite || query.patchPenalties.isPending}
              onClick={() => {
                const penalties: Record<string, number> = {}
                for (const [key, amount] of Object.entries(selected.penalties ?? {})) {
                  if (typeof amount === 'number' && Number.isFinite(amount)) penalties[key] = amount
                }
                for (const field of PENALTY_FIELDS) {
                  const raw = (draft[field.key] ?? '').trim()
                  if (!raw) {
                    delete penalties[field.key]
                    continue
                  }
                  const amount = Number(raw.replace(',', '.'))
                  if (!Number.isFinite(amount)) {
                    toast.error('Штраф укажите числом')
                    return
                  }
                  penalties[field.key] = amount
                }
                setForbidden(false)
                query.patchPenalties.mutate(
                  { id: selected.id, penalties },
                  {
                    onSuccess: () => setSelected(null),
                    onError: (error) => {
                      if (error instanceof ApiError && error.status === 403) setForbidden(true)
                    },
                  },
                )
              }}
            >
              Сохранить штрафы
            </Button>
          </CardContent>
        </Card>
      ) : null}
    </div>
  )
}