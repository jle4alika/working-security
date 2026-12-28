import { useState } from 'react'
import { useParams } from 'react-router-dom'

import { useWorkPermits } from '@/features/work-permit'
import { ModuleAccessGate } from '@/features/cabinet-module/ui/module-access-gate'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { EmptyStateCard } from '@/shared/ui/visual-states'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/field'
import { Input } from '@/shared/ui/input'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'
import { SelectableCardGrid } from '@/shared/ui/selectable-card-grid'

const TEMPLATE_LABELS: Record<string, string> = {
  height: 'Высота',
  fire: 'Огневые',
  ozp: 'ОЗР',
  electrical: 'Электро',
  general: 'Общий',
}

const WORKFLOW_LABELS: Record<string, string> = {
  draft: 'Черновик',
  issued: 'Выдан',
  daily: 'Ежедневный допуск',
  extended: 'Продлён',
  closed: 'Закрыт',
  void: 'Аннулирован',
}

const ROLE_LABELS: Record<string, string> = {
  executor: 'Исполнитель',
  supervisor: 'Руководитель работ',
  admitter: 'Допускающий',
}

function permitStatusLabel(workflow: string | undefined, status: string | undefined): string {
  if (workflow) return WORKFLOW_LABELS[workflow] ?? statusLabel(workflow)
  return statusLabel(status)
}

export function M14WorkPermitsPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const orgId = orgIdParam ?? ''
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [title, setTitle] = useState('Наряд-допуск')
  const [templateKind, setTemplateKind] = useState('general')
  const [participantId, setParticipantId] = useState('')
  const [participantRole, setParticipantRole] = useState('executor')
  const [trainingOk, setTrainingOk] = useState(true)
  const [medicalOk, setMedicalOk] = useState(true)
  const [ppeOk, setPpeOk] = useState(true)

  const {
    listQuery,
    permits,
    selected,
    employeesQuery,
    validationQuery,
    createMutation,
    addParticipantMutation,
    issueMutation,
    dailyMutation,
    extendPermitMutation,
    closeMutation,
    voidMutation,
    wordMutation,
    excelMutation,
  } = useWorkPermits({
    orgId,
    selectedId,
    title,
    templateKind,
    onCreated: (row) => setSelectedId(row.id),
  })

  const preview = validationQuery.data
  const canIssue = preview?.ready === true
  const workflow = selected?.workflow_status
  const canClose = !workflow || workflow === 'issued' || workflow === 'daily' || workflow === 'extended'
  const canVoid = !workflow || (workflow !== 'closed' && workflow !== 'void')

  return (
    <ModuleAccessGate orgId={orgId} error={listQuery.error} isLoading={listQuery.isLoading} title="Наряды-допуски">
      <div className="flex flex-col gap-6">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-semibold tracking-tight">M14 — Наряды-допуски</h1>
          <p className="text-sm text-muted-foreground">
            Проверка готовности бригады, выдача, закрытие и выгрузка документов.
          </p>
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Журнал нарядов</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              <FieldGroup>
                <Field>
                  <FieldLabel htmlFor="permit-title">Работы</FieldLabel>
                  <Input id="permit-title" value={title} onChange={(e) => setTitle(e.target.value)} />
                </Field>
                <Field>
                  <FieldLabel>Вид работ</FieldLabel>
                  <SelectableCardGrid
                    aria-label="Вид работ по наряду"
                    compact
                    columns={2}
                    value={templateKind}
                    onValueChange={setTemplateKind}
                    options={Object.entries(TEMPLATE_LABELS).map(([value, label]) => ({
                      value,
                      title: label,
                    }))}
                  />
                </Field>
                <Button type="button" disabled={!title.trim() || createMutation.isPending} onClick={() => createMutation.mutate()}>
                  Создать черновик
                </Button>
              </FieldGroup>
              {permits.length === 0 ? (
                <EmptyStateCard
                  title="Нарядов пока нет"
                  description="Укажите работы и вид, затем создайте черновик."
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
                  {permits.map((row) => (
                    <TableRow
                      key={row.id}
                      className="cursor-pointer"
                      onClick={() => setSelectedId(row.id)}
                      data-state={selected?.id === row.id ? 'selected' : undefined}
                    >
                      <TableCell>{row.title}</TableCell>
                      <TableCell>{permitStatusLabel(row.workflow_status, row.status)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Проверка перед выдачей</CardTitle>
              <CardDescription>
                {selected
                  ? `${selected.title} · ${TEMPLATE_LABELS[selected.template_kind ?? 'general']}`
                  : 'Выберите наряд'}
              </CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              {selected ? (
                <>
                  {preview ? (
                    <Alert variant={preview.ready ? 'default' : 'destructive'}>
                      <AlertTitle>{preview.ready ? 'Можно выдавать' : 'Есть блокировки'}</AlertTitle>
                      <AlertDescription className="flex flex-col gap-2">
                        {(preview.blockers ?? []).length === 0 ? (
                          <span>Все обязательные проверки пройдены.</span>
                        ) : (
                          (preview.blockers ?? []).map((blocker) => <span key={blocker}>{blocker}</span>)
                        )}
                        {(preview.participants ?? []).map((participant) =>
                          (participant.blockers ?? []).length > 0 ? (
                            <Badge key={`${participant.employee_id}-${participant.role}`} variant="destructive">
                              {ROLE_LABELS[participant.role] ?? statusLabel(participant.role)}:{' '}
                              {participant.blockers.join('; ')}
                            </Badge>
                          ) : null,
                        )}
                      </AlertDescription>
                    </Alert>
                  ) : null}

                  <FieldGroup>
                    <Field>
                      <FieldLabel htmlFor="permit-employee">Участник бригады</FieldLabel>
                      <Select value={participantId || undefined} onValueChange={setParticipantId}>
                        <SelectTrigger id="permit-employee" className="h-10 w-full">
                          <SelectValue placeholder="Выберите работника" />
                        </SelectTrigger>
                        <SelectContent>
                          {(employeesQuery.data ?? []).map((employee) => (
                            <SelectItem key={employee.id} value={employee.id}>
                              {employee.full_name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </Field>
                    <Field>
                      <FieldLabel htmlFor="permit-role">Роль</FieldLabel>
                      <Select value={participantRole} onValueChange={setParticipantRole}>
                        <SelectTrigger id="permit-role" className="h-10 w-full">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {Object.entries(ROLE_LABELS).map(([value, label]) => (
                            <SelectItem key={value} value={value}>
                              {label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </Field>
                    <div className="flex flex-col gap-2">
                      <label className="flex items-center gap-2 text-sm">
                        <Checkbox checked={trainingOk} onCheckedChange={(value) => setTrainingOk(value === true)} />
                        Обучение пройдено
                      </label>
                      <label className="flex items-center gap-2 text-sm">
                        <Checkbox checked={medicalOk} onCheckedChange={(value) => setMedicalOk(value === true)} />
                        Медосмотр пройден
                      </label>
                      <label className="flex items-center gap-2 text-sm">
                        <Checkbox checked={ppeOk} onCheckedChange={(value) => setPpeOk(value === true)} />
                        СИЗ выданы
                      </label>
                    </div>
                    <Button
                      type="button"
                      variant="outline"
                      disabled={!participantId || addParticipantMutation.isPending || workflow === 'closed' || workflow === 'void'}
                      onClick={() =>
                        addParticipantMutation.mutate({
                          permitId: selected.id,
                          employeeId: participantId,
                          role: participantRole,
                          trainingOk,
                          medicalOk,
                          ppeOk,
                        })
                      }
                    >
                      Добавить участника
                    </Button>
                  </FieldGroup>

                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      disabled={!canIssue || issueMutation.isPending}
                      onClick={() => issueMutation.mutate(selected.id)}
                    >
                      Выдать
                    </Button>
                    {(workflow === 'issued' || workflow === 'extended') ? (
                      <Button
                        type="button"
                        variant="secondary"
                        disabled={dailyMutation.isPending}
                        onClick={() => dailyMutation.mutate(selected.id)}
                      >
                        Ежедневный допуск
                      </Button>
                    ) : null}
                    {(workflow === 'issued' || workflow === 'daily') ? (
                      <Button
                        type="button"
                        variant="secondary"
                        disabled={extendPermitMutation.isPending}
                        onClick={() => extendPermitMutation.mutate(selected.id)}
                      >
                        Продлить
                      </Button>
                    ) : null}
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={!canClose || closeMutation.isPending}
                      onClick={() => closeMutation.mutate(selected.id)}
                    >
                      Закрыть
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      disabled={!canVoid || voidMutation.isPending}
                      onClick={() => voidMutation.mutate(selected.id)}
                    >
                      Аннулировать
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
                </>
              ) : (
                <EmptyStateCard
                  title="Наряд не выбран"
                  description="Слева нажмите «Создать черновик» или выберите строку в журнале, затем добавьте участников бригады и «Выдать»."
                />
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </ModuleAccessGate>
  )
}