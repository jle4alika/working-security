import { useParams } from 'react-router-dom'

import {
  cockpitDirectionTitle,
  cockpitFeedKindLabel,
  cockpitIndexScaleHint,
  cockpitStatusLabel,
  formatCockpitGlobalIndex,
} from '@/entities/cockpit'
import { usePublicCockpitSnapshot } from '@/features/cockpit'
import { queryErrorMessage } from '@/features/module-screen'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { PageTransition } from '@/shared/ui/page-transition'
import { Skeleton } from '@/shared/ui/skeleton'
import { EmptyStateCard } from '@/shared/ui/visual-states'

export function PublicCockpitPage() {
  const { token } = useParams<{ token: string }>()
  const { data, isLoading, isError, error } = usePublicCockpitSnapshot(token)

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

  if (isError || !data) {
    return (
      <main className="public-surface flex min-h-svh items-center">
        <div className="mx-auto w-full max-w-lg px-4 py-16 md:px-8">
          <Alert variant="destructive">
            <AlertTitle>Сводка недоступна</AlertTitle>
            <AlertDescription>
              {queryErrorMessage(error) || 'Ссылка устарела или сводка недоступна.'}
            </AlertDescription>
          </Alert>
        </div>
      </main>
    )
  }

  const indexText = formatCockpitGlobalIndex(data.radar.global_index, data.radar.directions)
  const numericIndex = indexText === 'Нет данных' ? null : Number.parseInt(indexText, 10)

  return (
    <main className="public-surface min-h-svh">
      <PageTransition transitionKey={token ?? 'cockpit'}>
        <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-16 md:px-8">
          <header className="flex flex-col gap-3">
            <p className="text-sm font-medium text-primary">
              Сводка пульта для руководителя (без входа в систему)
            </p>
            <h1 className="text-3xl font-semibold tracking-tight">{data.organization_name}</h1>
            {data.expires_at ? (
              <p className="text-sm text-muted-foreground">Действует до: {data.expires_at}</p>
            ) : null}
          </header>

          <Card className="shadow-elevated">
            <CardHeader>
              <CardTitle>Индекс организации</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-2">
              <span className="text-3xl font-semibold tabular-nums">{indexText}</span>
              {numericIndex != null ? (
                <span className="text-sm text-muted-foreground">
                  {cockpitIndexScaleHint(numericIndex)}
                </span>
              ) : null}
            </CardContent>
          </Card>

          <div className="grid gap-3 md:grid-cols-2">
            {Object.entries(data.radar.directions).map(([code, direction]) => (
              <Card key={code}>
                <CardHeader>
                  <CardTitle className="text-base">{cockpitDirectionTitle(code)}</CardTitle>
                </CardHeader>
                <CardContent className="flex items-center justify-between gap-2 text-sm">
                  <span>{direction.value == null ? 'Нет данных' : direction.value}</span>
                  <Badge variant="secondary">{cockpitStatusLabel(direction.status)}</Badge>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Лента за {data.feed.days} дней</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-2">
              {data.feed.events.length === 0 ? (
                <EmptyStateCard
                  title="Событий нет"
                  description="За выбранный период в ленте нет записей."
                />
              ) : (
                data.feed.events.map((event, index) => (
                  <div
                    key={`${event.kind}-${event.occurred_at}-${index}`}
                    className="flex flex-wrap items-center justify-between gap-2 text-sm"
                  >
                    <span>{cockpitFeedKindLabel(event.kind)}</span>
                    <span className="text-muted-foreground">{event.occurred_at}</span>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      </PageTransition>
    </main>
  )
}
