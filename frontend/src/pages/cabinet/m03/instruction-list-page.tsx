import { useState } from 'react'
import { Link, useNavigate, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { instructionWorkflowLabel, useInstructionList } from '@/features/instruction'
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CabinetOutletContext = { orgId: string; subscription?: SubscriptionMe }

export function InstructionListPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('')

  const { data, isLoading, isError, error, create } = useInstructionList({
    orgId,
    title,
    onCreated: (project) => {
      setOpen(false)
      setTitle('')
      navigate(ROUTES.cabinetM03Detail(orgId, project.id))
    },
  })

  const dialog = (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button type="button">Новая инструкция</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новая инструкция по должности</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-2">
          <Label htmlFor="instr-title">Должность / название</Label>
          <Input
            id="instr-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Инструкция для слесаря"
          />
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
      title="Инструкции"
      isLoading={isLoading}
      isError={isError}
      error={error}
      isEmpty={!isLoading && !isError && (data?.length ?? 0) === 0}
      emptyTitle="Инструкций пока нет"
      emptyDescription="Нажмите «Новая инструкция», затем на странице проекта заполните разделы текста и сохраните."
      emptyAction={dialog}
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Инструкции</h1>
        {dialog}
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Проекты инструкций</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead>
                <TableHead>Статус выпуска</TableHead>
                <TableHead>Пересмотр</TableHead>
                <TableHead className="text-right">Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(data ?? []).map((row) => (
                <TableRow key={row.id}>
                  <TableCell className="font-medium">{row.title}</TableCell>
                  <TableCell>
                    <Badge variant="secondary">{instructionWorkflowLabel(row.workflow_status)}</Badge>
                  </TableCell>
                  <TableCell>{row.review_due_date ?? '—'}</TableCell>
                  <TableCell className="text-right">
                    <Button variant="link" asChild>
                      <Link to={ROUTES.cabinetM03Detail(orgId, row.id)}>Открыть</Link>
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