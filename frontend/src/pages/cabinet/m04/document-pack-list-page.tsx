import { useState } from 'react'
import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { documentPackStatusLabel, useDocumentPackList } from '@/features/document-pack'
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

export function DocumentPackListPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('')

  const { data, isLoading, isError, error, create } = useDocumentPackList({
    orgId,
    title,
    onCreated: () => {
      setOpen(false)
      setTitle('')
    },
  })

  const dialog = (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button type="button">Новый пакет</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Новая сборка пакета документов</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-2">
          <Label htmlFor="pack-title">Название</Label>
          <Input
            id="pack-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Пакет СУОТ 2026"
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
      title="Пакет документов"
      isLoading={isLoading}
      isError={isError}
      error={error}
      isEmpty={!isLoading && !isError && (data?.length ?? 0) === 0}
      emptyTitle="Сборок пакета пока нет"
      emptyDescription="Создайте запуск, загрузите анкету и соберите архив ZIP."
      emptyAction={dialog}
    >
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Пакет документов</h1>
        {dialog}
      </div>
      <Card>
        <CardHeader>
          <CardTitle>История сборок</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead>
                <TableHead>Статус</TableHead>
                <TableHead className="text-right">Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(data ?? []).map((row) => (
                <TableRow key={row.id}>
                  <TableCell className="font-medium">{row.title}</TableCell>
                  <TableCell>
                    <Badge variant="secondary">{documentPackStatusLabel(row.status)}</Badge>
                  </TableCell>
                  <TableCell className="text-right">
                    <Button variant="link" asChild>
                      <Link to={ROUTES.cabinetM04Detail(orgId, row.id)}>Открыть</Link>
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