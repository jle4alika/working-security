import { useState } from 'react'

import type { SfrActivity } from '@/entities/admin'
import { useAdminSfrActivities } from '@/features/admin/hooks/use-admin-sfr-activities'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { WriteForbiddenAlert } from '@/features/admin/ui/write-forbidden-alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Checkbox } from '@/shared/ui/checkbox'
import { EmptyStateCard, ListSkeletonCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

export function AdminSfrActivitiesPage() {
  const { data: user } = useCurrentUser()
  const canWrite = Boolean(user?.is_superuser)

  const [code, setCode] = useState('')
  const [title, setTitle] = useState('')
  const [normRef, setNormRef] = useState('')
  const [writeForbidden, setWriteForbidden] = useState(false)
  const [editing, setEditing] = useState<SfrActivity | null>(null)

  const { query, create, patch, remove } = useAdminSfrActivities({
    code,
    title,
    normRef,
    onCreated: () => {
      setCode('')
      setTitle('')
      setNormRef('')
      setWriteForbidden(false)
    },
    onForbidden: () => setWriteForbidden(true),
  })

  if (query.isLoading) {
    return <ListSkeletonCard title="Мероприятия СФР" rows={6} />
  }

  if (query.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Ошибка загрузки мероприятий СФР</AlertTitle>
        <AlertDescription>
          <UserFacingError error={query.error} fallback="Не удалось загрузить справочник. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  const activities = query.data ?? []

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Мероприятия СФР (М17)</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Справочник по 347н/497н. Оператор видит список; создание, правка и удаление — суперпользователь.
        </p>
      </div>

      {canWrite ? (
        <Card>
          <CardHeader>
            <CardTitle>Новое мероприятие</CardTitle>
            <CardDescription>Добавление доступно только суперпользователю.</CardDescription>
          </CardHeader>
          <CardContent>
            <form
              className="flex flex-col gap-4"
              onSubmit={(event) => {
                event.preventDefault()
                create.mutate()
              }}
            >
              <FieldGroup className="grid gap-4 md:grid-cols-3">
                <Field>
                  <FieldLabel htmlFor="sfr-code">Код</FieldLabel>
                  <Input
                    id="sfr-code"
                    required
                    value={code}
                    onChange={(event) => setCode(event.target.value)}
                  />
                </Field>
                <Field>
                  <FieldLabel htmlFor="sfr-title">Название</FieldLabel>
                  <Input
                    id="sfr-title"
                    required
                    value={title}
                    onChange={(event) => setTitle(event.target.value)}
                  />
                </Field>
                <Field>
                  <FieldLabel htmlFor="sfr-norm">Норма</FieldLabel>
                  <Input
                    id="sfr-norm"
                    value={normRef}
                    onChange={(event) => setNormRef(event.target.value)}
                  />
                </Field>
              </FieldGroup>
              {writeForbidden ? <WriteForbiddenAlert /> : null}
              <Button type="submit" className="w-fit" disabled={create.isPending}>
                Добавить мероприятие
              </Button>
            </form>
          </CardContent>
        </Card>
      ) : (
        <WriteForbiddenAlert />
      )}

      <Card>
        <CardHeader>
          <CardTitle>Справочник мероприятий</CardTitle>
          <CardDescription>{activities.length} записей по 347н/497н</CardDescription>
        </CardHeader>
        <CardContent>
          {activities.length === 0 ? (
            <EmptyStateCard title="Записей нет" description="Добавьте первое мероприятие для расчётов M17." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Код</TableHead>
                  <TableHead>Название</TableHead>
                  <TableHead>Норма</TableHead>
                  <TableHead>Статус</TableHead>
                  {canWrite ? <TableHead className="text-right">Действия</TableHead> : null}
                </TableRow>
              </TableHeader>
              <TableBody>
                {activities.map((row, index) => (
                  <MotionTableRow key={row.id} index={index}>
                    <TableCell className="font-mono text-sm">{row.code}</TableCell>
                    <TableCell>{row.title}</TableCell>
                    <TableCell className="text-sm">{row.norm_ref || '—'}</TableCell>
                    <TableCell>
                      <Badge variant={row.is_active ? 'secondary' : 'outline'}>
                        {row.is_active ? 'Активно' : 'Неактивно'}
                      </Badge>
                    </TableCell>
                    {canWrite ? (
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-2">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            onClick={() => {
                              setWriteForbidden(false)
                              setEditing({ ...row })
                            }}
                          >
                            Изменить
                          </Button>
                          <Button
                            type="button"
                            size="sm"
                            variant="destructive"
                            disabled={remove.isPending}
                            onClick={() => {
                              if (!window.confirm(`Удалить мероприятие ${row.code}?`)) return
                              setWriteForbidden(false)
                              remove.mutate(row.id)
                            }}
                          >
                            Удалить
                          </Button>
                        </div>
                      </TableCell>
                    ) : null}
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Dialog open={Boolean(editing)} onOpenChange={(open) => !open && setEditing(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Изменить мероприятие {editing?.code}</DialogTitle>
          </DialogHeader>
          {editing ? (
            <div className="flex flex-col gap-4">
              <Field>
                <FieldLabel htmlFor="sfr-edit-title">Название</FieldLabel>
                <Input
                  id="sfr-edit-title"
                  value={editing.title}
                  onChange={(event) => setEditing({ ...editing, title: event.target.value })}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="sfr-edit-norm">Норма</FieldLabel>
                <Input
                  id="sfr-edit-norm"
                  value={editing.norm_ref}
                  onChange={(event) => setEditing({ ...editing, norm_ref: event.target.value })}
                />
              </Field>
              <label className="flex items-center gap-2 text-sm">
                <Checkbox
                  checked={editing.is_active}
                  onCheckedChange={(checked) =>
                    setEditing({ ...editing, is_active: checked === true })
                  }
                />
                Активно в расчётах
              </label>
              {writeForbidden ? <WriteForbiddenAlert /> : null}
            </div>
          ) : null}
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setEditing(null)}>
              Отмена
            </Button>
            <Button
              type="button"
              disabled={!editing?.title.trim() || patch.isPending}
              onClick={() => {
                if (!editing) return
                patch.mutate(
                  {
                    id: editing.id,
                    body: {
                      title: editing.title.trim(),
                      norm_ref: editing.norm_ref.trim(),
                      is_active: editing.is_active,
                    },
                  },
                  { onSuccess: () => setEditing(null) },
                )
              }}
            >
              Сохранить
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}