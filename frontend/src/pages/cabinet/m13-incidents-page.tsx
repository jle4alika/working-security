import { useState } from 'react'
import { useParams } from 'react-router-dom'

import { type IncidentCase } from '@/entities/incident'
import { statusLabel } from '@/shared/lib/ru-labels'
import { useIncidents } from '@/features/incident'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard } from '@/shared/ui/visual-states'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/field'
import { Input } from '@/shared/ui/input'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

const CASE_KIND_LABELS: Record<string, string> = {
  dangerous_situation: 'Опасная ситуация',
  microtrauma: 'Микротравма',
  accident: 'Несчастный случай',
}

const SEVERITY_LABELS: Record<string, string> = {
  low: 'Низкая',
  medium: 'Средняя',
  high: 'Высокая',
  fatal: 'Смертельная',
}

export function M13IncidentsPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const orgId = orgIdParam ?? ''
  const [selected, setSelected] = useState<IncidentCase | null>(null)
  const [newTitle, setNewTitle] = useState('Новое происшествие')
  const [caseKind, setCaseKind] = useState('dangerous_situation')
  const [severity, setSeverity] = useState('low')

  const {
    listQuery,
    analyticsQuery,
    stagesQuery,
    createMutation,
    completeStageMutation,
    extendMutation,
    refreshDetailMutation,
    wordMutation,
    excelMutation,
  } = useIncidents({
    orgId,
    newTitle,
    caseKind,
    severity,
    selected,
    onCreated: (row) => {
      setSelected(row)
      setNewTitle('Новое происшествие')
    },
    onDetailRefreshed: setSelected,
  })

  const handleSelect = (row: IncidentCase) => {
    setSelected(row)
    if (row.workflow_status) return
    refreshDetailMutation.mutate(row.id)
  }

  return (
    <ModuleAccessGate orgId={orgId} error={listQuery.error} isLoading={listQuery.isLoading} title="Происшествия и микротравмы">
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold tracking-tight">M13 — Происшествия и микротравмы</h1>
          <p className="text-sm text-muted-foreground">
            Регистрация случаев, этапы расследования, аналитика и выгрузка Word/Excel.
          </p>
        </div>

        {analyticsQuery.data ? (
          <Card>
            <CardHeader>
              <CardTitle>Аналитика</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-3">
              <Badge variant="outline">
                Дней без НС:{' '}
                {analyticsQuery.data.days_without_accident ?? 'нет зарегистрированных НС'}
              </Badge>
              {Object.entries(analyticsQuery.data.by_kind ?? {}).map(([key, count]) => (
                <Badge key={`kind-${key}`} variant="outline">
                  {CASE_KIND_LABELS[key] ?? statusLabel(key)}: {count}
                </Badge>
              ))}
              {Object.entries(analyticsQuery.data.by_severity ?? {}).map(([key, count]) => (
                <Badge key={`severity-${key}`} variant="secondary">
                  {SEVERITY_LABELS[key] ?? statusLabel(key)}: {count}
                </Badge>
              ))}
            </CardContent>
          </Card>
        ) : null}

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Журнал</CardTitle>
              <CardDescription>{(listQuery.data ?? []).length} записей</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              <FieldGroup>
                <Field>
                  <FieldLabel htmlFor="incident-title">Краткое описание</FieldLabel>
                  <Input id="incident-title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
                </Field>
                <Field>
                  <FieldLabel htmlFor="incident-kind">Вид случая</FieldLabel>
                  <select
                    id="incident-kind"
                    className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                    value={caseKind}
                    onChange={(event) => setCaseKind(event.target.value)}
                  >
                    {Object.entries(CASE_KIND_LABELS).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                </Field>
                <Field>
                  <FieldLabel htmlFor="incident-severity">Тяжесть</FieldLabel>
                  <select
                    id="incident-severity"
                    className="h-10 rounded-lg border border-input bg-background px-3 text-sm"
                    value={severity}
                    onChange={(event) => setSeverity(event.target.value)}
                  >
                    {Object.entries(SEVERITY_LABELS).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                </Field>
                <Button
                  type="button"
                  disabled={!newTitle.trim() || createMutation.isPending}
                  onClick={() => createMutation.mutate()}
                >
                  Зарегистрировать
                </Button>
              </FieldGroup>
              {(listQuery.data ?? []).length === 0 ? (
                <EmptyStateCard
                  title="Случаев пока нет"
                  description="Зарегистрируйте первое происшествие формой выше."
                />
              ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Название</TableHead>
                    <TableHead>Статус</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {(listQuery.data ?? []).map((row) => (
                    <TableRow
                      key={row.id}
                      className="cursor-pointer"
                      onClick={() => handleSelect(row)}
                      data-state={selected?.id === row.id ? 'selected' : undefined}
                    >
                      <TableCell>{row.title}</TableCell>
                      <TableCell>{statusLabel(row.workflow_status ?? row.status)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Карточка случая</CardTitle>
              <CardDescription>
                {selected ? selected.title : 'Выберите запись в журнале'}
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              {selected ? (
                <>
                  <div className="flex flex-col gap-1 text-sm text-muted-foreground">
                    {selected.case_kind ? (
                      <span>Вид: {CASE_KIND_LABELS[selected.case_kind] ?? selected.case_kind}</span>
                    ) : null}
                    {selected.severity ? (
                      <span>Тяжесть: {SEVERITY_LABELS[selected.severity] ?? selected.severity}</span>
                    ) : null}
                    {selected.investigation_due_at ? (
                      <span>Срок расследования: {selected.investigation_due_at}</span>
                    ) : null}
                  </div>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Этап</TableHead>
                        <TableHead>Срочный</TableHead>
                        <TableHead>Завершён</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {(stagesQuery.data ?? []).map((stage) => (
                        <TableRow key={stage.id || stage.stage_key}>
                          <TableCell>{stage.title}</TableCell>
                          <TableCell>{stage.is_urgent ? 'Да' : '—'}</TableCell>
                          <TableCell>
                            {stage.completed_at ? (
                              'Да'
                            ) : (
                              <Button
                                type="button"
                                size="sm"
                                variant="outline"
                                disabled={!stage.id || completeStageMutation.isPending}
                                onClick={() => completeStageMutation.mutate(stage.id)}
                              >
                                Отметить
                              </Button>
                            )}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                  <div className="flex flex-col gap-2">
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      disabled={extendMutation.isPending}
                      onClick={() => extendMutation.mutate(selected.id)}
                    >
                      Продлить срок
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      disabled={wordMutation.isPending}
                      onClick={() => wordMutation.mutate(selected.id)}
                    >
                      Скачать документ
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      disabled={excelMutation.isPending}
                      onClick={() => excelMutation.mutate(selected.id)}
                    >
                      Скачать таблицу
                    </Button>
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={refreshDetailMutation.isPending}
                      onClick={() => refreshDetailMutation.mutate(selected.id)}
                    >
                      Обновить карточку
                    </Button>
                  </div>
                  <GeneratedFileNote />
                  </div>
                </>
              ) : (
                <p className="text-sm text-muted-foreground">Нет выбранного случая</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </ModuleAccessGate>
  )
}