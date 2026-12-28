import { useAdminReferenceEditions } from '@/features/admin/hooks/use-admin-reference-editions'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { EmptyStateCard, ListSkeletonCard, MotionTableRow } from '@/shared/ui/visual-states'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/shared/ui/table'

export function AdminReferenceEditionsPage() {
  const query = useAdminReferenceEditions()

  if (query.isLoading) {
    return <ListSkeletonCard title="Редакции справочников" rows={5} />
  }

  if (query.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Ошибка загрузки редакций</AlertTitle>
        <AlertDescription>
          <UserFacingError error={query.error} fallback="Не удалось загрузить редакции. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  const rows = query.data ?? []

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-xl font-semibold">Редакции справочников</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Версионируемые справочники с публикацией на prod. Источник для чек-листа и форм приложения Б.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Версии справочников</CardTitle>
          <CardDescription>{rows.length} редакций в системе</CardDescription>
        </CardHeader>
        <CardContent>
          {rows.length === 0 ? (
            <EmptyStateCard title="Редакций нет" description="После загрузки справочников версии появятся здесь." />
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Код</TableHead>
                  <TableHead>Версия</TableHead>
                  <TableHead>Опубликовано</TableHead>
                  <TableHead>Источник</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rows.map((row, index) => (
                  <MotionTableRow key={row.id} index={index}>
                    <TableCell className="font-medium">{row.code}</TableCell>
                    <TableCell>
                      <Badge variant="outline">v{row.version}</Badge>
                    </TableCell>
                    <TableCell className="text-sm">
                      {row.published_at
                        ? new Date(row.published_at).toLocaleDateString('ru-RU')
                        : '—'}
                    </TableCell>
                    <TableCell className="max-w-xs truncate text-sm">
                      {row.source_uri ? (
                        <a
                          href={row.source_uri}
                          className="text-primary hover:underline"
                          target="_blank"
                          rel="noreferrer"
                        >
                          {row.source_uri}
                        </a>
                      ) : (
                        '—'
                      )}
                    </TableCell>
                  </MotionTableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}