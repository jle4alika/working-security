import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { orgLimitLabel, type BillingPeriod, type PublicTariff } from '@/entities/public-billing'
import { formatRub, usePublicBilling } from '@/features/public-billing'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { cn } from '@/shared/lib/utils'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/shared/ui/card'
import { MotionStagger, MotionStaggerItem } from '@/shared/ui/motion-stagger'
import { Skeleton } from '@/shared/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { SectionHeading, vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'

function TariffCard({ tariff, period }: { tariff: PublicTariff; period: BillingPeriod }) {
  const location = useLocation()
  return (
    <Card
      className={cn(
        'relative h-full overflow-hidden shadow-elevated transition-transform duration-200 motion-safe:hover:-translate-y-0.5',
        tariff.recommended && 'ring-2 ring-primary',
      )}
    >
      {tariff.recommended ? <span className="absolute inset-x-0 top-0 h-1 bg-primary" aria-hidden /> : null}
      <CardHeader className="gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <CardTitle className="text-lg">{tariff.name}</CardTitle>
          {tariff.recommended ? <Badge>Рекомендуем</Badge> : null}
        </div>
        <CardDescription>
          {orgLimitLabel(tariff.org_limit)}
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col gap-3">
        <p className="text-3xl font-semibold tracking-tight">{formatRub(tariff.price)}</p>
        <p className="text-sm text-muted-foreground">
          {period === 'year'
            ? `≈ ${formatRub(tariff.monthly_equivalent)} в месяц при оплате за год`
            : 'Оплата за месяц'}
        </p>
        <ul className="flex flex-col gap-1.5 text-sm text-muted-foreground">
          <li>Модули согласно матрице тарифа</li>
          <li className={cn(tariff.includes_extended && 'font-medium text-extended')}>
            {tariff.includes_extended ? 'Расширенные M18–M21 включены' : 'Без расширенных M18–M21'}
          </li>
        </ul>
      </CardContent>
      <CardFooter className="flex flex-col gap-2">
        <Button asChild className="w-full" variant={tariff.recommended ? 'default' : 'outline'}>
          <Link to={ROUTES.authRegister}>Зарегистрироваться</Link>
        </Button>
        <Button asChild className="w-full" variant="secondary">
          <Link
            to={{
              pathname: location.pathname,
              search: `?tariff=${encodeURIComponent(tariff.code)}`,
              hash: '#contact',
            }}
          >
            Запросить счёт
          </Link>
        </Button>
      </CardFooter>
    </Card>
  )
}

function TariffSkeletons() {
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {Array.from({ length: 5 }).map((_, index) => (
        <Card key={index} className="shadow-elevated">
          <CardHeader className="gap-2">
            <Skeleton className="h-5 w-28" />
            <Skeleton className="h-4 w-24" />
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            <Skeleton className="h-8 w-32" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-4/5" />
          </CardContent>
          <CardFooter>
            <Skeleton className="h-10 w-full" />
          </CardFooter>
        </Card>
      ))}
    </div>
  )
}

export function TariffSection() {
  const [period, setPeriod] = useState<BillingPeriod>('month')
  const { data, isLoading, isError, error, refetch } = usePublicBilling(period)

  return (
    <section id="tariffs" className={cn(vitrinaSectionClass, 'scroll-mt-24')}>
      <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
        <SectionHeading
          eyebrow="Подписка"
          title="Тарифы"
          description="Пять уровней подписки. Цены на экране — актуальные, как в каталоге."
        />
        <ToggleGroup
          type="single"
          value={period}
          onValueChange={(value) => {
            if (value === 'month' || value === 'year') setPeriod(value)
          }}
          variant="outline"
          className="self-start bg-card"
        >
          <ToggleGroupItem value="month" aria-label="Месяц">
            Месяц
          </ToggleGroupItem>
          <ToggleGroupItem value="year" aria-label="Год">
            Год
          </ToggleGroupItem>
        </ToggleGroup>
      </div>

      {isLoading ? <TariffSkeletons /> : null}

      {isError ? (
        <Alert variant="destructive">
          <AlertTitle>Не удалось загрузить тарифы</AlertTitle>
          <AlertDescription className="flex flex-col gap-3">
            <UserFacingError error={error} fallback="Не удалось загрузить тарифы. Обновите страницу." />
            <Button type="button" variant="outline" size="sm" className="w-fit" onClick={() => refetch()}>
              Повторить
            </Button>
          </AlertDescription>
        </Alert>
      ) : null}

      {!isLoading && !isError && (data?.tariffs?.length ?? 0) === 0 ? (
        <Alert>
          <AlertTitle>Тарифы пока недоступны</AlertTitle>
          <AlertDescription>Сейчас тарифы не опубликованы. Обновите страницу чуть позже или оставьте заявку на подключение.</AlertDescription>
        </Alert>
      ) : null}

      {!isLoading && !isError && (data?.tariffs?.length ?? 0) > 0 ? (
        <MotionStagger key={period} className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {(data?.tariffs ?? []).map((tariff) => (
            <MotionStaggerItem key={tariff.code} className="h-full">
              <TariffCard tariff={tariff} period={period} />
            </MotionStaggerItem>
          ))}
        </MotionStagger>
      ) : null}
    </section>
  )
}
