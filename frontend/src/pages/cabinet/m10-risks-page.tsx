import { useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'

import { useRiskCards } from '@/features/risk-assessment'
import { statusLabel } from '@/shared/lib/ru-labels'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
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

function riskLevelVariant(code: string | undefined): 'default' | 'secondary' | 'destructive' | 'outline' {
  if (code === 'extreme' || code === 'high') return 'destructive'
  if (code === 'medium') return 'secondary'
  return 'outline'
}

function riskLevelText(level: { code?: string; label?: string } | null | undefined): string {
  if (!level) return 'Уровень не указан'
  return level.label || statusLabel(level.code)
}

export function M10RisksPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const orgId = orgIdParam ?? ''
  const [positionFilter, setPositionFilter] = useState('')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [newTitle, setNewTitle] = useState('')
  const [newPosition, setNewPosition] = useState('')

  const { listQuery, createMutation, scoreMutation, patchMutation, wordMutation, excelMutation } =
    useRiskCards({
    orgId,
    newTitle,
    newPosition,
    onCreated: (row) => {
      setNewTitle('')
      setNewPosition('')
      setSelectedId(row.id)
    },
  })

  const filtered = useMemo(() => {
    const items = listQuery.data ?? []
    const needle = positionFilter.trim().toLowerCase()
    if (!needle) return items
    return items.filter((row) => row.position_title?.toLowerCase().includes(needle))
  }, [listQuery.data, positionFilter])

  const selected = useMemo(
    () => filtered.find((row) => row.id === selectedId) ?? listQuery.data?.find((r) => r.id === selectedId),
    [filtered, listQuery.data, selectedId],
  )

  return (
    <ModuleAccessGate
      orgId={orgId}
      error={listQuery.error}
      isLoading={listQuery.isLoading}
      title="Оценка профессиональных рисков"
    >
      <div className="flex flex-col gap-6">
        <PageHeader
          title="M10 — Оценка профессиональных рисков"
          description="Карты по должностям: тяжесть и вероятность, уровень риска и пересчёт балла."
        />

        <Card>
          <CardHeader>
            <CardTitle>Фильтр по должности</CardTitle>
          </CardHeader>
          <CardContent>
            <FieldGroup>
              <Field>
                <FieldLabel htmlFor="position-filter">Должность</FieldLabel>
                <Input
                  id="position-filter"
                  value={positionFilter}
                  onChange={(event) => setPositionFilter(event.target.value)}
                  placeholder="Начните ввод названия должности"
                />
              </Field>
            </FieldGroup>
          </CardContent>
        </Card>

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Карты риска</CardTitle>
              <CardDescription>{filtered.length} записей</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              {filtered.length === 0 ? (
                <EmptyStateCard
                  title="Карт пока нет"
                  description="Справа укажите название и должность и создайте первую карту."
                />
              ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Название</TableHead>
                    <TableHead>Должность</TableHead>
                    <TableHead>Балл</TableHead>
                    <TableHead>Уровень</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filtered.map((row) => (
                    <TableRow
                      key={row.id}
                      className="cursor-pointer"
                      data-state={selectedId === row.id ? 'selected' : undefined}
                      onClick={() => setSelectedId(row.id)}
                    >
                      <TableCell className="truncate">{row.title}</TableCell>
                      <TableCell className="truncate">{row.position_title || '—'}</TableCell>
                      <TableCell>{row.risk_score}</TableCell>
                      <TableCell>
                        <Badge variant={riskLevelVariant(row.risk_level?.code)}>
                          {riskLevelText(row.risk_level)}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              )}
            </CardContent>
          </Card>

          <div className="flex flex-col gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Новая карта</CardTitle>
              </CardHeader>
              <CardContent>
                <FieldGroup>
                  <Field>
                    <FieldLabel htmlFor="risk-title">Название карты</FieldLabel>
                    <Input id="risk-title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} />
                  </Field>
                  <Field>
                    <FieldLabel htmlFor="risk-position">Должность</FieldLabel>
                    <Input
                      id="risk-position"
                      value={newPosition}
                      onChange={(e) => setNewPosition(e.target.value)}
                    />
                  </Field>
                  <Button
                    type="button"
                    disabled={!newTitle.trim() || createMutation.isPending}
                    onClick={() => createMutation.mutate()}
                  >
                    Создать
                  </Button>
                </FieldGroup>
              </CardContent>
            </Card>

            {selected ? (
              <Card>
                <CardHeader>
                  <CardTitle>{selected.title}</CardTitle>
                  <CardDescription>
                    Тяжесть {selected.severity} × вероятность {selected.probability} ={' '}
                    <strong>{selected.risk_score}</strong>
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex flex-col gap-4">
                  <Alert>
                    <AlertTitle>Уровень риска</AlertTitle>
                    <AlertDescription className="flex items-center gap-2">
                      <Badge variant={riskLevelVariant(selected.risk_level?.code)}>
                        {riskLevelText(selected.risk_level)}
                      </Badge>
                      <span className="text-muted-foreground">
                        диапазон {selected.risk_level?.min ?? '—'}–{selected.risk_level?.max ?? '—'}
                      </span>
                    </AlertDescription>
                  </Alert>
                  <FieldGroup>
                    <Field>
                      <FieldLabel htmlFor="risk-severity">Тяжесть (1–5)</FieldLabel>
                      <Input
                        id="risk-severity"
                        type="number"
                        min={1}
                        max={5}
                        defaultValue={selected.severity}
                        key={`sev-${selected.id}-${selected.severity}`}
                        onBlur={(event) => {
                          const severity = Number.parseInt(event.target.value, 10)
                          if (!Number.isInteger(severity) || severity < 1 || severity > 5) return
                          if (severity === selected.severity) return
                          patchMutation.mutate({
                            id: selected.id,
                            severity,
                            probability: selected.probability,
                          })
                        }}
                      />
                    </Field>
                    <Field>
                      <FieldLabel htmlFor="risk-probability">Вероятность (1–5)</FieldLabel>
                      <Input
                        id="risk-probability"
                        type="number"
                        min={1}
                        max={5}
                        defaultValue={selected.probability}
                        key={`prob-${selected.id}-${selected.probability}`}
                        onBlur={(event) => {
                          const probability = Number.parseInt(event.target.value, 10)
                          if (!Number.isInteger(probability) || probability < 1 || probability > 5) return
                          if (probability === selected.probability) return
                          patchMutation.mutate({
                            id: selected.id,
                            severity: selected.severity,
                            probability,
                          })
                        }}
                      />
                    </Field>
                  </FieldGroup>
                  <p className="text-sm text-muted-foreground">
                    Краткая выгрузка Word или Excel по выбранной карте.
                  </p>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      variant="outline"
                      disabled={scoreMutation.isPending}
                      onClick={() => scoreMutation.mutate(selected.id)}
                    >
                      Пересчитать балл
                    </Button>
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={patchMutation.isPending}
                      onClick={() =>
                        patchMutation.mutate({
                          id: selected.id,
                          severity: Math.min(5, selected.severity + 1),
                          probability: selected.probability,
                        })
                      }
                    >
                      +1 тяжесть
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
                  </div>
                  <GeneratedFileNote />
                </CardContent>
              </Card>
            ) : null}
          </div>
        </div>
      </div>
    </ModuleAccessGate>
  )
}

function PageHeader({ title, description }: { title: string; description: string }) {
  return (
    <div className="flex flex-col gap-1">
      <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
      <p className="text-sm text-muted-foreground">{description}</p>
    </div>
  )
}