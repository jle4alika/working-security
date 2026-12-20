import { useParams } from 'react-router-dom'

import { usePublicAuditReport } from '@/features/audit-inspection'
import { queryErrorMessage } from '@/features/module-screen'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { PageTransition } from '@/shared/ui/page-transition'
import { Skeleton } from '@/shared/ui/skeleton'
import { EmptyStateCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

export function PublicAuditPage() {
  const { token } = useParams<{ token: string }>()

  const { data, isLoading, isError, error } = usePublicAuditReport(token)

  if (isLoading) {
    return (
      <main className="public-surface min-h-svh">
        <div className="mx-auto flex max-w-3xl flex-col gap-4 px-4 py-16 md:px-8">
          <Skeleton className="h-4 w-40" />
          <Skeleton className="h-10 w-72" />
          <Skeleton className="h-48 w-full rounded-xl" />
        </div>
      </main>
    )
  }

  if (isError || !data?.audit) {
    return (
      <main className="public-surface flex min-h-svh items-center">
        <div className="mx-auto w-full max-w-lg px-4 py-16 md:px-8">
        <Alert variant="destructive">
          <AlertTitle>Отчёт недоступен</AlertTitle>
          <AlertDescription>
            {queryErrorMessage(error) || 'Ссылка устарела или отчёт удалён.'}
          </AlertDescription>
        </Alert>
        </div>
      </main>
    )
  }

  const { audit } = data
  const penalties = audit.penalties ?? {}
  const items = audit.items ?? []

  return (
    <main className="public-surface min-h-svh">
      <PageTransition transitionKey={token ?? 'audit'}>
      <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-16 md:px-8">
      <header className="flex flex-col gap-3">
        <p className="text-sm font-medium text-primary">Сводка для руководителя (без входа в систему)</p>
        <h1 className="text-3xl font-semibold tracking-tight">{audit.title}</h1>
        <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
          {audit.inspection_date ? <span>Дата проверки: {audit.inspection_date}</span> : null}
          <Badge variant="secondary">{statusLabel(audit.status)}</Badge>
          {data.expires_at ? <span>Действует до: {data.expires_at}</span> : null}
        </div>
      </header>

      <Card className="shadow-elevated">
        <CardHeader>
          <CardTitle>Штрафы (сводка)</CardTitle>
        </CardHeader>
        <CardContent className="text-sm">
          Должностные лица: {penalties.dl ?? 0} · ИП: {penalties.ip ?? 0} · ЮЛ: {penalties.ul ?? 0}
        </CardContent>
      </Card>

      <Card className="shadow-elevated">
        <CardHeader>
          <CardTitle>Нарушения по чек-листу</CardTitle>
        </CardHeader>
        <CardContent>
          {items.length === 0 ? (
            <EmptyStateCard title="Нарушений нет" description="По опубликованному отчёту не передано пунктов чек-листа." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Пункт</TableHead>
                  <TableHead>Ответ</TableHead>
                  <TableHead>Основание</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {items.map((item, index) => (
                  <MotionTableRow key={`${item.text}-${index}`} index={index}>
                    <TableCell>{item.text}</TableCell>
                    <TableCell>{item.answer}</TableCell>
                    <TableCell>{item.legal_basis ?? '—'}</TableCell>
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {audit.remediation_status ? (
        <p className="text-sm text-muted-foreground">
          Статус плана устранения: {audit.remediation_status}
        </p>
      ) : null}
      </div>
      </PageTransition>
    </main>
  )
}