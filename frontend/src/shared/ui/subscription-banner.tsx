import { Link } from 'react-router-dom'

import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'

type SubscriptionBannerProps = {
  billingHref: string
  blocked: boolean
  moduleForbidden?: boolean
}

export function SubscriptionBanner({
  billingHref,
  blocked,
  moduleForbidden = false,
}: SubscriptionBannerProps) {
  const showModule = moduleForbidden && !blocked

  if (!blocked && !showModule) return null

  return (
    <Alert variant="destructive" className="rounded-none border-x-0 border-t-0">
      <AlertTitle>{showModule ? 'Модуль недоступен' : 'Подписка ограничена'}</AlertTitle>
      <AlertDescription className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <span>
          {showModule
            ? 'Модуль недоступен по текущей подписке. Выберите тариф с нужным набором разделов.'
            : 'Пробный период завершён или подписка истекла. Оформите оплату, чтобы продолжить работу.'}
        </span>
        <Button variant="secondary" size="sm" asChild>
          <Link to={billingHref}>Перейти к оплате</Link>
        </Button>
      </AlertDescription>
    </Alert>
  )
}
