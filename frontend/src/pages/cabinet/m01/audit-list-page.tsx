import { Link, useOutletContext, useParams } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import type { SubscriptionMe } from '@/entities/subscription'
import { CreateAuditDialog, useAuditList } from '@/features/audit-inspection'
import { AuditOfflineSyncPanel } from '@/features/audit-offline-sync'
import { ModuleScreenState } from '@/features/module-screen'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

type CabinetOutletContext = {
  subscription?: SubscriptionMe
  orgId: string
}

export function AuditListPage() {
  const { orgId: orgIdParam } = useParams<{ orgId: string }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''
  const { data, isLoading, isError, error } = useAuditList(orgId)
  const createForm = <CreateAuditDialog orgId={orgId} />
  const listEmpty = !isLoading && !isError && (data?.length ?? 0) === 0

  return (
    <div className="flex flex-col gap-4">
      <AuditOfflineSyncPanel orgId={orgId} />
      <ModuleScreenState
        orgId={orgId}
        title="Аудит по чек-листу"
        isLoading={isLoading}
        isError={isError}
        error={error}
        isEmpty={listEmpty}
        emptyTitle="Проверок пока нет"
        emptyDescription="Создайте проверку и заполните пункты чек-листа. Черновик без сети можно сохранить в очереди выше."
        emptyAction={createForm}
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-2xl font-semibold tracking-tight">Аудит по чек-листу</h1>
          {createForm}
        </div>
        <Card>
          <CardHeader>
            <CardTitle>Список проверок</CardTitle>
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
                      <Badge variant="secondary">{statusLabel(row.status)}</Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      <Button variant="link" asChild>
                        <Link to={ROUTES.cabinetM01Detail(orgId, row.id)}>Открыть</Link>
                      </Button>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </ModuleScreenState>
    </div>
  )
}
