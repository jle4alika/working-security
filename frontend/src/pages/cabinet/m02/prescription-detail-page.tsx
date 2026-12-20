import { useState } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { prescriptionWorkflowLabel, stageLabel, usePrescriptionDetail } from '@/features/prescription'
import { ModuleScreenState, queryErrorMessage } from '@/features/module-screen'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { GeneratedFileNote } from '@/shared/ui/generated-file-note'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function PrescriptionDetailPage() {
  const { orgId: orgIdParam, roundId } = useParams<{ orgId: string; roundId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [department, setDepartment] = useState('')
  const [measure, setMeasure] = useState('')
  const [dueDate, setDueDate] = useState('')

  const { roundQuery, violationsQuery, addViolation, remediate, closeRound, word, excel } =
    usePrescriptionDetail({
    orgId,
    roundId,
    department,
    measure,
    dueDate,
    onViolationAdded: () => {
      setDepartment('')
      setMeasure('')
      setDueDate('')
    },
  })

  if (!roundId) return null

  return (
    <ModuleScreenState
      orgId={orgId}
      title="Обход"
      isLoading={roundQuery.isLoading}
      isError={roundQuery.isError}
      error={roundQuery.error}
    >
      <Button variant="link" className="w-fit px-0" asChild>
        <Link to={ROUTES.cabinetModule(orgId, 'M02')}>← К журналу</Link>
      </Button>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">{roundQuery.data?.title}</h1>
          <p className="text-sm text-muted-foreground">
            {stageLabel(roundQuery.data?.stage)} ·{' '}
            <Badge variant="secondary">
              {prescriptionWorkflowLabel(roundQuery.data?.workflow_status)}
            </Badge>
          </p>
          {roundQuery.data?.audit_inspection_id ? (
            <Button variant="link" className="h-auto px-0" asChild>
              <Link to={ROUTES.cabinetM01Detail(orgId, roundQuery.data.audit_inspection_id)}>
                Связанная проверка аудита
              </Link>
            </Button>
          ) : null}
        </div>
        <div className="flex max-w-sm flex-col items-start gap-2">
          <div className="flex flex-wrap gap-2">
            {roundQuery.data?.workflow_status === 'ready_to_close' ? (
              <Button
                type="button"
                disabled={closeRound.isPending}
                onClick={() => closeRound.mutate()}
              >
                Закрыть обход
              </Button>
            ) : null}
            <Button type="button" variant="outline" disabled={word.isPending} onClick={() => word.mutate()}>
              Скачать предписание
            </Button>
            <Button type="button" variant="outline" disabled={excel.isPending} onClick={() => excel.mutate()}>
              Скачать реестр
            </Button>
          </div>
          <GeneratedFileNote />
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Новое нарушение</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          <div className="flex flex-col gap-2">
            <Label htmlFor="dept">Подразделение</Label>
            <Input id="dept" value={department} onChange={(e) => setDepartment(e.target.value)} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="measure">Мера устранения</Label>
            <Input id="measure" value={measure} onChange={(e) => setMeasure(e.target.value)} />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="due">Срок</Label>
            <Input id="due" type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
          </div>
          <Button
            type="button"
            disabled={!measure.trim() || addViolation.isPending}
            onClick={() => addViolation.mutate()}
          >
            Добавить
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Нарушения</CardTitle>
        </CardHeader>
        <CardContent>
          {violationsQuery.isError ? (
            <p className="text-sm text-destructive">{queryErrorMessage(violationsQuery.error)}</p>
          ) : (violationsQuery.data?.length ?? 0) === 0 ? (
            <p className="text-sm text-muted-foreground">Нарушений нет.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Подразделение</TableHead>
                  <TableHead>Мера</TableHead>
                  <TableHead>Срок</TableHead>
                  <TableHead>Статус</TableHead>
                  <TableHead className="text-right">Действие</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(violationsQuery.data ?? []).map((row) => (
                  <TableRow key={row.id}>
                    <TableCell>{row.department_name}</TableCell>
                    <TableCell>{row.measure}</TableCell>
                    <TableCell>{row.due_date ?? '—'}</TableCell>
                    <TableCell>
                      {row.overdue ? (
                        <Badge variant="destructive">Просрочено</Badge>
                      ) : row.remediated_at ? (
                        <Badge variant="secondary">Устранено</Badge>
                      ) : (
                        <Badge>Открыто</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      {!row.remediated_at ? (
                        <Button
                          type="button"
                          size="sm"
                          variant="ghost"
                          disabled={remediate.isPending}
                          onClick={() => remediate.mutate(row.id)}
                        >
                          Устранено
                        </Button>
                      ) : null}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </ModuleScreenState>
  )
}