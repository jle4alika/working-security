import { Link, useParams } from 'react-router-dom'

import { usePublicEquipment } from '@/features/public-share'
import { ROUTES } from '@/shared/config/routes'
import { ApiError } from '@/shared/api/client'
import { statusLabel } from '@/shared/lib/ru-labels'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'

function equipmentLinkError(error: unknown): string {
  if (error instanceof ApiError && error.status === 404) {
    return 'Ссылка на оборудование недействительна. Попросите специалиста выпустить новую QR-бирку.'
  }
  if (error instanceof ApiError && error.status === 403) {
    return 'Просмотр по этой ссылке закрыт. Попросите специалиста выпустить новую бирку.'
  }
  return 'Не удалось открыть карточку оборудования. Проверьте ссылку и обновите страницу.'
}

export function PublicEquipmentPage() {
  const { token } = useParams<{ token: string }>()

  const resolveQuery = usePublicEquipment(token)

  if (!token) {
    return (
      <main className="mx-auto max-w-lg p-6">
        <p className="text-sm text-muted-foreground">Некорректная QR-ссылка.</p>
      </main>
    )
  }

  return (
    <main className="mx-auto flex min-h-svh max-w-lg flex-col justify-center gap-4 p-6">
      <div className="text-center text-sm">
        <Link to={ROUTES.home} className="text-muted-foreground underline-offset-4 hover:underline">
          Рабочая безопасность
        </Link>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Оборудование</CardTitle>
          <CardDescription>Публичные данные по QR-бирке (без персональных данных владельца).</CardDescription>
        </CardHeader>
        <CardContent>
          {resolveQuery.isLoading ? <Skeleton className="h-24 w-full" /> : null}
          {resolveQuery.error ? (
            <p className="text-sm text-destructive">{equipmentLinkError(resolveQuery.error)}</p>
          ) : null}
          {resolveQuery.data?.public ? (
            <dl className="grid gap-2 text-sm">
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">Наименование</dt>
                <dd className="font-medium text-right">{resolveQuery.data.public.title || '—'}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">Статус</dt>
                <dd>
                  <Badge variant="secondary">{statusLabel(resolveQuery.data.public.status)}</Badge>
                </dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">Инв. №</dt>
                <dd>{resolveQuery.data.public.inventory_number ?? '—'}</dd>
              </div>
              <div className="flex justify-between gap-4">
                <dt className="text-muted-foreground">След. осмотр</dt>
                <dd>{resolveQuery.data.public.next_inspection_due ?? '—'}</dd>
              </div>
            </dl>
          ) : resolveQuery.data ? (
            <p className="text-sm text-muted-foreground">Сервер не прислал публичные поля карточки.</p>
          ) : null}
        </CardContent>
      </Card>
    </main>
  )
}