import { useState } from 'react'

import { useAdminAuditLog } from '@/features/admin/hooks/use-admin-audit-log'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { EmptyStateCard, ListSkeletonCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

const PAGE_SIZE = 50

export function AdminAuditLogPage() {
  const [offset, setOffset] = useState(0)
  const [actorUserId, setActorUserId] = useState('')
  const [actionFilter, setActionFilter] = useState('')
  const [applied, setApplied] = useState({ actorUserId: '', actionFilter: '' })

  const query = useAdminAuditLog({
    limit: PAGE_SIZE,
    offset,
    actorUserId: applied.actorUserId,
    actionFilter: applied.actionFilter,
  })

  if (query.isLoading) {
    return <ListSkeletonCard title="Журнал административных действий" rows={6} />
  }

  if (query.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Не удалось загрузить журнал</AlertTitle>
        <AlertDescription>
          <UserFacingError error={query.error} fallback="Не удалось загрузить журнал. Проверьте соединение." />
        </AlertDescription>
      </Alert>
    )
  }

  const log = query.data
  if (!log) {
    return null
  }

  const { items, total, limit } = log
  const canPrev = offset > 0
  const canNext = offset + limit < total

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Журнал аудита</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Записи административных действий. Всего: {total}
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Фильтры журнала</CardTitle>
          <CardDescription>Поиск по актору и типу административного действия.</CardDescription>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-col gap-4"
            onSubmit={(event) => {
              event.preventDefault()
              setOffset(0)
              setApplied({ actorUserId: actorUserId.trim(), actionFilter: actionFilter.trim() })
            }}
          >
            <FieldGroup className="grid gap-4 md:grid-cols-2">
              <Field>
                <FieldLabel htmlFor="audit-actor">Кто выполнил действие</FieldLabel>
                <Input
                  id="audit-actor"
                  value={actorUserId}
                  onChange={(event) => setActorUserId(event.target.value)}
                  placeholder="Идентификатор пользователя"
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="audit-action">Какое действие</FieldLabel>
                <Input
                  id="audit-action"
                  value={actionFilter}
                  onChange={(event) => setActionFilter(event.target.value)}
                  placeholder="Например: активация подписки"
                />
              </Field>
            </FieldGroup>
            <Button type="submit" className="w-fit">
              Применить фильтры
            </Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>События</CardTitle>
          <CardDescription>
            {offset + 1}–{Math.min(offset + PAGE_SIZE, total)} из {total}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {items.length === 0 ? (
            <EmptyStateCard title="Записей не найдено" description="Попробуйте сбросить или изменить фильтры." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Время</TableHead>
                  <TableHead>Действие</TableHead>
                  <TableHead>Сущность</TableHead>
                  <TableHead>Актор</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {items.map((row, index) => (
                  <MotionTableRow key={row.id} index={index}>
                    <TableCell className="text-sm whitespace-nowrap">
                      {row.created_at ? new Date(row.created_at).toLocaleString('ru-RU') : '—'}
                    </TableCell>
                    <TableCell className="font-mono text-sm">{row.action}</TableCell>
                    <TableCell className="text-sm">
                      <Badge variant="outline">{row.entity_type}</Badge>
                      {row.entity_id ? ` · ${row.entity_id.slice(0, 8)}…` : ''}
                    </TableCell>
                    <TableCell className="font-mono text-sm">{row.actor_user_id.slice(0, 8)}…</TableCell>
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <div className="flex items-center gap-2">
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={!canPrev}
          onClick={() => setOffset((value) => Math.max(0, value - PAGE_SIZE))}
        >
          Назад
        </Button>
        <span className="text-muted-foreground text-sm">
          {offset + 1}–{Math.min(offset + PAGE_SIZE, total)} из {total}
        </span>
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={!canNext}
          onClick={() => setOffset((value) => value + PAGE_SIZE)}
        >
          Вперёд
        </Button>
      </div>
    </div>
  )
}