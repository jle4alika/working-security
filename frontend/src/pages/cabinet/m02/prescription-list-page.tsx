import { useState } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { prescriptionWorkflowLabel, stageLabel, usePrescriptionList } from '@/features/prescription'
import { ModuleScreenState } from '@/features/module-screen'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function PrescriptionListPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('')
  const [stage, setStage] = useState('I')

  const { data, isLoading, isError, error, create } = usePrescriptionList({
    orgId,
    title,
    stage,
    onCreated: () => {
      setOpen(false)
      setTitle('')
    },
  })

  const createDialog = (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button type="button">Новый обход</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новый обход / предписание</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <Label htmlFor="round-title">Название</Label>
            <Input
              id="round-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Обход I ступени — склад"
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label>Ступень</Label>
            <ToggleGroup
              type="single"
              value={stage}
              onValueChange={(value) => value && setStage(value)}
              variant="outline"
            >
              <ToggleGroupItem value="I">I</ToggleGroupItem>
              <ToggleGroupItem value="II">II</ToggleGroupItem>
              <ToggleGroupItem value="III">III</ToggleGroupItem>
              <ToggleGroupItem value="specialist">Специалист ОТ</ToggleGroupItem>
            </ToggleGroup>
          </div>
        </div>
        <DialogFooter>
          <Button type="button" disabled={!title.trim() || create.isPending} onClick={() => create.mutate()}>
            Создать
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )

  return (
    <ModuleScreenState
      orgId={orgId}
      title="Предписания и контроль"
      isLoading={isLoading}
      isError={isError}
      error={error}
      isEmpty={!isLoading && !isError && (data?.length ?? 0) === 0}
      emptyTitle="Обходов пока нет"
      emptyDescription="Создайте обход и зафиксируйте нарушения."
      emptyAction={createDialog}
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Предписания и контроль</h1>
        {createDialog}
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Журнал обходов</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead>
                <TableHead>Ступень</TableHead>
                <TableHead>Статус</TableHead>
                <TableHead className="text-right">Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(data ?? []).map((row) => (
                <TableRow key={row.id}>
                  <TableCell className="font-medium">
                    {row.title}
                    {row.has_overdue_violations ? (
                      <Badge variant="destructive" className="ml-2">
                        Просрочка
                      </Badge>
                    ) : null}
                  </TableCell>
                  <TableCell>{stageLabel(row.stage)}</TableCell>
                  <TableCell>
                    <Badge variant="secondary">{prescriptionWorkflowLabel(row.workflow_status)}</Badge>
                  </TableCell>
                  <TableCell className="text-right">
                    <Button variant="link" asChild>
                      <Link to={ROUTES.cabinetM02Detail(orgId, row.id)}>Открыть</Link>
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </ModuleScreenState>
  )
}