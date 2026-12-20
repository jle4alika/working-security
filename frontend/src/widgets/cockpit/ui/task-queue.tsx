import { Link } from 'react-router-dom'

import { type CockpitTask, cockpitTaskKindLabel, taskDeepLink } from '@/entities/cockpit'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type TaskQueuePageProps = {
  orgId: string
  tasks: CockpitTask[]
}

function formatDue(due?: string | null): string {
  if (!due) return '—'
  return due.slice(0, 10)
}

export function TaskQueuePage({ orgId, tasks }: TaskQueuePageProps) {
  if (tasks.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Очередь дел</CardTitle>
          <CardDescription>
            Очередь пуста. Просрочки из предписаний, обучения и табеля появятся здесь сами.
          </CardDescription>
        </CardHeader>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Очередь дел</CardTitle>
        <CardDescription>Просрочки и события с переходом в модуль-источник</CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Тип</TableHead>
              <TableHead>Задача</TableHead>
              <TableHead>Срок</TableHead>
              <TableHead>Статус</TableHead>
              <TableHead className="text-right">Действие</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {tasks.map((task) => {
              const targetOrgId = task.organization_id || orgId
              const href = targetOrgId
                ? taskDeepLink(targetOrgId, task.kind, task.source_module)
                : undefined
              return (
                <TableRow key={task.id}>
                  <TableCell>
                    <Badge variant="secondary">{cockpitTaskKindLabel(task.kind)}</Badge>
                  </TableCell>
                  <TableCell>{task.title}</TableCell>
                  <TableCell className="tabular-nums">{formatDue(task.due_date)}</TableCell>
                  <TableCell>{statusLabel(task.status)}</TableCell>
                  <TableCell className="text-right">
                    {href ? (
                      <Button variant="outline" size="sm" asChild>
                        <Link to={href}>Перейти</Link>
                      </Button>
                    ) : (
                      <span className="text-sm text-muted-foreground">—</span>
                    )}
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}