import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { usePublicModule } from '@/features/public-module/hooks/use-public-module'
import { getModuleByCode, getModuleBySlug } from '@/shared/config/modules'
import { ApiError } from '@/shared/api/client'
import { cn } from '@/shared/lib/utils'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { FeatureNotFound } from '@/widgets/public-feature/ui/feature-not-found'

type FeatureDetailProps = {
  routeParam?: string
}

export function FeatureDetail({ routeParam }: FeatureDetailProps) {
  const localMeta =
    getModuleBySlug(routeParam ?? '') ?? getModuleByCode((routeParam ?? '').toUpperCase())
  const apiCode = localMeta?.code ?? (routeParam?.match(/^M\d{2}$/i) ? routeParam.toUpperCase() : undefined)

  const { data, isLoading, isError, error } = usePublicModule(apiCode)

  if (!localMeta && !apiCode) {
    return <FeatureNotFound slug={routeParam} />
  }

  if (isLoading) {
    return (
      <div className="mx-auto flex w-full max-w-3xl flex-col gap-4 px-4 py-16 md:px-8">
        <Skeleton className="h-4 w-28" />
        <Skeleton className="h-10 w-2/3" />
        <Skeleton className="h-40 w-full rounded-xl" />
      </div>
    )
  }

  if (isError && error instanceof ApiError && error.status === 404) {
    return <FeatureNotFound slug={routeParam} />
  }

  const title = data?.title ?? localMeta?.title ?? routeParam
  const isExtended = localMeta?.isExtended ?? false

  return (
    <article className="mx-auto flex w-full max-w-3xl flex-col gap-8 px-4 py-16 md:px-8">
      <div className="flex flex-col gap-4">
        <Button asChild variant="ghost" size="sm" className="w-fit">
          <Link to={ROUTES.billing}>← К тарифам</Link>
        </Button>
        <div className="flex flex-wrap items-center gap-2">
          {localMeta ? <Badge variant="outline">{localMeta.code}</Badge> : null}
          {isExtended ? <Badge variant="extended">Расширенный модуль</Badge> : null}
        </div>
        <h1 className="text-3xl font-semibold tracking-tight md:text-4xl">{title}</h1>
        <p className="max-w-2xl text-base leading-relaxed text-muted-foreground">
          {isExtended
            ? 'Доступен на старших тарифах с расширенными модулями M18–M21.'
            : 'Входит в основную матрицу тарифов — точный набор зависит от выбранного плана.'}
        </p>
      </div>

      <Card className={cn('shadow-elevated', isExtended && 'border-extended/40 bg-extended/10')}>
        <CardHeader>
          <CardTitle>Описание</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-4 text-sm leading-relaxed text-muted-foreground">
          {isError && !(error instanceof ApiError && error.status === 404) ? (
            <p className="text-destructive">
              {error instanceof Error ? error.message : 'Ошибка загрузки описания'}
            </p>
          ) : null}
          <p>
            {data?.description?.trim() || 'Сервер не прислал описание этого модуля.'}
          </p>
        </CardContent>
      </Card>

      <div className="flex flex-wrap gap-3">
        <Button asChild size="lg">
          <Link to={ROUTES.authRegister}>Зарегистрироваться</Link>
        </Button>
        <Button asChild variant="outline" size="lg">
          <Link to={`${ROUTES.billing}#tariffs`}>Сравнить тарифы</Link>
        </Button>
      </div>
    </article>
  )
}
