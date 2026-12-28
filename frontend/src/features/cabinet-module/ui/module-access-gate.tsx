import type { ReactNode } from 'react'

import { isSubscriptionBlocked } from '@/entities/subscription'
import { useCabinetOutlet } from '@/features/cabinet-module/hooks/use-cabinet-outlet'
import { isModuleForbidden } from '@/features/cabinet-module/lib/module-access'
import { ROUTES } from '@/shared/config/routes'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { ModulePageSkeleton } from '@/shared/ui/module-page-skeleton'
import { SubscriptionBanner } from '@/shared/ui/subscription-banner'

type ModuleAccessGateProps = {
  orgId: string
  error: unknown
  isLoading: boolean
  title: string
  children: ReactNode
}

export function ModuleAccessGate({ orgId, error, isLoading, title, children }: ModuleAccessGateProps) {
  const { subscription } = useCabinetOutlet()
  const forbidden = isModuleForbidden(error)
  const blocked = subscription
    ? isSubscriptionBlocked(subscription.status, subscription.trial_active)
    : false

  if (forbidden) {
    return (
      <div className="flex flex-col gap-4">
        <SubscriptionBanner
          billingHref={ROUTES.cabinetBilling(orgId)}
          blocked={blocked}
          moduleForbidden
        />
        <p className="text-sm text-muted-foreground">
          Раздел «{title}» не входит в текущий тариф. Откройте «Тариф и оплата» и выберите тариф, где этот раздел есть.
        </p>
      </div>
    )
  }

  if (isLoading) {
    return <ModulePageSkeleton title={title} variant="table" />
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Раздел не открылся</AlertTitle>
        <AlertDescription>
          <UserFacingError error={error} fallback="Не удалось загрузить данные." /> Обновите страницу или выберите
          другой модуль в меню.
        </AlertDescription>
      </Alert>
    )
  }

  return <>{children}</>
}