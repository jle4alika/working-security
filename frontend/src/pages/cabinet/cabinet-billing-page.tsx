import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import type { BillingPeriod, PublicTariff } from '@/entities/public-billing'
import { BillingTariffCard, useCabinetCheckout } from '@/features/cabinet-billing'
import { ROUTES } from '@/shared/config/routes'
import { usePublicBilling } from '@/features/public-billing'
import { subscriptionStatusLabel, useSubscriptionMe } from '@/features/subscription'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/shared/ui/card'
import { MotionStagger, MotionStaggerItem } from '@/shared/ui/motion-stagger'
import { Skeleton } from '@/shared/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'

function isRedirectPaymentUrl(url: string | null): url is string {
  if (!url) return false
  return /^https?:\/\//i.test(url) && !url.includes('/billing/mock/complete/')
}

function formatDay(value: string | null | undefined): string | null {
  if (!value) return null
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return null
  return date.toLocaleDateString('ru-RU')
}

function isHigherTariff(current: PublicTariff | undefined, next: PublicTariff): boolean {
  if (!current) return true
  if (next.code === current.code) return false
  if (current.org_limit == null) return false
  if (next.org_limit == null) return true
  if (next.org_limit > current.org_limit) return true
  return next.includes_extended && !current.includes_extended
}

export function CabinetBillingPage() {
  const [period, setPeriod] = useState<BillingPeriod>('month')
  const [offerAccepted, setOfferAccepted] = useState(false)
  const { data: billing, isLoading, isError, refetch } = usePublicBilling(period)
  const { data: subscription } = useSubscriptionMe()
  const flow = useCabinetCheckout(period, offerAccepted)

  const showActivate =
    subscription?.status === 'pending_activation' && subscription.pending_tariff_code
  const canUpgrade = subscription?.status === 'active'
  const trialActive = subscription?.status === 'trial' && subscription.trial_active
  const expired =
    subscription?.status === 'expired' ||
    (subscription?.status === 'trial' && !subscription.trial_active)
  const tariffTitle = (code: string | null | undefined) =>
    (billing?.tariffs ?? []).find((tariff) => tariff.code === code)?.name
  const currentTariff = useMemo(
    () => (billing?.tariffs ?? []).find((tariff) => tariff.code === subscription?.tariff_code),
    [billing?.tariffs, subscription?.tariff_code],
  )
  const trialEnds = formatDay(subscription?.trial_ends_at)
  const periodEnds = formatDay(subscription?.period_end)
  const actionPending = canUpgrade ? flow.upgrade.isPending : flow.checkout.isPending

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8">
      <div className="flex flex-col gap-2">
        <p className="text-sm font-medium text-primary">Подписка</p>
        <h1 className="text-3xl font-semibold tracking-tight">Тариф и оплата</h1>
        <p className="text-sm text-muted-foreground">Оплата для выбранной организации.</p>
        {subscription ? (
          <p className="text-sm text-muted-foreground">
            Состояние подписки: {subscriptionStatusLabel(subscription.status, subscription.trial_active)}
            {tariffTitle(subscription.tariff_code) ? ` · ${tariffTitle(subscription.tariff_code)}` : ''}
            {tariffTitle(subscription.pending_tariff_code)
              ? ` · ждёт активации: ${tariffTitle(subscription.pending_tariff_code)}`
              : ''}
            {periodEnds ? ` · период до ${periodEnds}` : ''}
          </p>
        ) : null}
      </div>

      {trialActive ? (
        <Alert>
          <AlertTitle>Пробный период</AlertTitle>
          <AlertDescription>
            {trialEnds ? `Пробный доступ действует до ${trialEnds}. ` : ''}
            Сейчас открыты реестр работников (M05), пульт (M15)
            {subscription?.trial_selected_module
              ? ` и выбранный раздел ${subscription.trial_selected_module}`
              : ''}
            . Оплата не завершает пробный период: купленный тариф ждёт ручного включения.
          </AlertDescription>
        </Alert>
      ) : null}

      {expired ? (
        <Alert variant="destructive">
          <AlertTitle>Подписка истекла</AlertTitle>
          <AlertDescription>
            Рабочие разделы закрыты. Записи, документы и фото сохранены. Оформите тариф, чтобы снова
            открыть доступ.
          </AlertDescription>
        </Alert>
      ) : null}

      {subscription?.status === 'pending_activation' ? (
        <Alert>
          <AlertTitle>Тариф ожидает активации</AlertTitle>
          <AlertDescription>
            Оплата принята, купленный план ещё не включён. Пока действуют правила пробного периода.
            Включите тариф кнопкой ниже — после этого откроется матрица оплаченного плана.
          </AlertDescription>
        </Alert>
      ) : null}

      {canUpgrade ? (
        <Alert>
          <AlertTitle>Активная подписка</AlertTitle>
          <AlertDescription>
            Сейчас можно повысить тариф: лимит организаций вырастет сразу. Понижение через кабинет
            недоступно.
          </AlertDescription>
        </Alert>
      ) : null}

      {flow.actionMessage ? (
        <Alert>
          <AlertTitle>Готово</AlertTitle>
          <AlertDescription>{flow.actionMessage}</AlertDescription>
        </Alert>
      ) : null}
      {flow.checkoutError ? (
        <Alert variant="destructive">
          <AlertTitle>Ошибка</AlertTitle>
          <AlertDescription>{flow.checkoutError}</AlertDescription>
        </Alert>
      ) : null}

      {canUpgrade ? null : (
        <label className="flex max-w-xl items-start gap-3 text-sm">
          <Checkbox
            checked={offerAccepted}
            onCheckedChange={(checked) => setOfferAccepted(checked === true)}
            aria-label="Принимаю оферту"
          />
          <span>
            Принимаю{' '}
            <Link to={ROUTES.legal} className="underline">
              оферту
            </Link>{' '}
            перед оплатой. Без этого тариф не оформляется.
          </span>
        </label>
      )}

      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-muted-foreground">
          {canUpgrade ? 'Выберите срок для сравнения цен и тариф для повышения' : 'Выберите срок и тариф'}
        </p>
        <ToggleGroup
          type="single"
          variant="outline"
          value={period}
          onValueChange={(value) => value && setPeriod(value as BillingPeriod)}
          className="bg-card"
        >
          <ToggleGroupItem value="month">Месяц</ToggleGroupItem>
          <ToggleGroupItem value="year">Год</ToggleGroupItem>
        </ToggleGroup>
      </div>

      {isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <Card key={i} className="shadow-elevated">
              <CardHeader className="gap-2">
                <Skeleton className="h-5 w-32" />
                <Skeleton className="h-4 w-24" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-8 w-28" />
              </CardContent>
              <CardFooter>
                <Skeleton className="h-8 w-full" />
              </CardFooter>
            </Card>
          ))}
        </div>
      ) : null}
      {isError ? (
        <Alert variant="destructive">
          <AlertTitle>Не загрузились тарифы</AlertTitle>
          <AlertDescription>
            Не удалось показать тарифы. Обновите страницу.
            <Button type="button" variant="link" className="px-0" onClick={() => void refetch()}>
              Повторить
            </Button>
          </AlertDescription>
        </Alert>
      ) : null}

      {billing ? (
        <MotionStagger key={period} className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {(billing.tariffs ?? []).map((tariff) => {
            const isCurrent = canUpgrade && tariff.code === subscription?.tariff_code
            const canRaise = canUpgrade && isHigherTariff(currentTariff, tariff)
            const actionLabel = canUpgrade
              ? isCurrent
                ? 'Текущий тариф'
                : canRaise
                  ? 'Повысить тариф'
                  : 'Понижение недоступно'
              : 'Оформить подписку'
            return (
              <MotionStaggerItem key={tariff.code} className="h-full">
                <BillingTariffCard
                  tariff={tariff}
                  period={period}
                  pending={actionPending}
                  disabled={canUpgrade ? !canRaise : !offerAccepted}
                  actionLabel={actionLabel}
                  onCheckout={(code) => {
                    if (canUpgrade) {
                      flow.upgrade.mutate(code)
                      return
                    }
                    flow.checkout.mutate(code)
                  }}
                />
              </MotionStaggerItem>
            )
          })}
        </MotionStagger>
      ) : null}

      {flow.paymentId ? (
        <Card className="shadow-elevated">
          <CardHeader>
            <CardTitle>Проверка оплаты</CardTitle>
            <CardDescription>
              {flow.mockCompleteUrl
                ? 'Банковская оплата на этом стенде не подключена. Подтвердите платёж кнопкой ниже.'
                : 'Откройте ссылку оплаты. Когда банк подтвердит платёж, активируйте тариф.'}
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            <p className="text-sm text-muted-foreground">Номер платежа сохранён.</p>
            {isRedirectPaymentUrl(flow.paymentUrl) ? (
              <p className="text-sm">
                <a href={flow.paymentUrl!} className="underline" target="_blank" rel="noreferrer">
                  Перейти к оплате
                </a>
              </p>
            ) : null}
          </CardContent>
          {flow.mockCompleteUrl ? (
            <CardFooter className="flex flex-wrap gap-2">
              <Button
                type="button"
                disabled={flow.mockComplete.isPending}
                onClick={() => flow.mockComplete.mutate()}
              >
                Подтвердить оплату
              </Button>
            </CardFooter>
          ) : null}
        </Card>
      ) : null}

      {showActivate ? (
        <Card className="shadow-elevated">
          <CardHeader>
            <CardTitle>Активация тарифа</CardTitle>
            <CardDescription>
              После успешной оплаты подтвердите переход на оплаченный тариф. Пробный период сам не
              заканчивается.
            </CardDescription>
          </CardHeader>
          <CardFooter>
            <Button type="button" disabled={flow.activate.isPending} onClick={() => flow.activate.mutate()}>
              Активировать оплаченный тариф
            </Button>
          </CardFooter>
        </Card>
      ) : null}

      <Card className="shadow-elevated">
        <CardHeader>
          <CardTitle>Счёт для юридического лица</CardTitle>
          <CardDescription>
            Онлайн-оплата идёт картой. Для счёта организации оставьте заявку на витрине: банковский
            шлюз для счетов в кабинете не подключён.
          </CardDescription>
        </CardHeader>
        <CardFooter>
          <Button variant="outline" asChild>
            <Link to={`${ROUTES.billing}#contact`}>Запросить счёт</Link>
          </Button>
        </CardFooter>
      </Card>
    </div>
  )
}
