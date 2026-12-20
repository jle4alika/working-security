import { orgLimitLabel, type BillingPeriod, type PublicTariff } from '@/entities/public-billing'
import { formatRub } from '@/shared/lib/format-money'
import { cn } from '@/shared/lib/utils'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/shared/ui/card'

export function BillingTariffCard({
  tariff,
  period,
  onCheckout,
  pending,
  disabled = false,
  actionLabel,
}: {
  tariff: PublicTariff
  period: BillingPeriod
  onCheckout: (code: string) => void
  pending: boolean
  disabled?: boolean
  actionLabel?: string
}) {
  return (
    <Card
      className={cn(
        'relative h-full overflow-hidden shadow-elevated transition-transform duration-200 motion-safe:hover:-translate-y-0.5',
        tariff.recommended && 'ring-2 ring-primary',
      )}
    >
      {tariff.recommended ? <span className="absolute inset-x-0 top-0 h-1 bg-primary" aria-hidden /> : null}
      <CardHeader>
        <div className="flex flex-wrap items-center gap-2">
          <CardTitle className="text-lg">{tariff.name}</CardTitle>
          {tariff.recommended ? <Badge>Рекомендуем</Badge> : null}
        </div>
        <CardDescription>{orgLimitLabel(tariff.org_limit)}</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col gap-2">
        <p className="text-3xl font-semibold tracking-tight">{formatRub(tariff.price)}</p>
        <p className="text-sm text-muted-foreground">
          {period === 'year'
            ? `≈ ${formatRub(tariff.monthly_equivalent)} / мес при оплате за год`
            : 'Оплата за месяц'}
        </p>
      </CardContent>
      <CardFooter>
        <Button
          type="button"
          className="w-full"
          variant={tariff.recommended ? 'default' : 'outline'}
          disabled={pending || disabled}
          onClick={() => onCheckout(tariff.code)}
        >
          {pending ? 'Оформление…' : (actionLabel ?? 'Оформить подписку')}
        </Button>
      </CardFooter>
    </Card>
  )
}
