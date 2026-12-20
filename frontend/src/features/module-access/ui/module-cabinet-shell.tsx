import type { ReactNode } from 'react'

import { isSubscriptionBlocked, type SubscriptionMe } from '@/entities/subscription'
import { ROUTES } from '@/shared/config/routes'
import { getModuleByCode, type ModuleCode } from '@/shared/config/modules'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { SubscriptionBanner } from '@/shared/ui/subscription-banner'

type ModuleCabinetShellProps = {
  code: ModuleCode
  orgId: string
  subscription: SubscriptionMe | undefined
  moduleForbidden: boolean
  isLoading?: boolean
  children: ReactNode
}

export function ModuleCabinetShell({
  code,
  orgId,
  subscription,
  moduleForbidden,
  isLoading,
  children,
}: ModuleCabinetShellProps) {
  const module = getModuleByCode(code)
  const blocked = subscription
    ? isSubscriptionBlocked(subscription.status, subscription.trial_active)
    : false

  if (!module) {
    return null
  }

  return (
    <div className="flex flex-col gap-4">
      <SubscriptionBanner
        billingHref={ROUTES.cabinetBilling(orgId)}
        blocked={blocked}
        moduleForbidden={moduleForbidden}
      />
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center gap-2">
            <CardTitle>
              {module.code} — {module.title}
            </CardTitle>
            {module.isExtended ? <Badge variant="extended">Расширенный</Badge> : null}
          </div>
          <CardDescription>
            Раздел старшего тарифа. Ниже — данные выбранной организации.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-4">
          {isLoading ? (
            <div className="flex flex-col gap-2">
              <Skeleton className="h-8 w-full" />
              <Skeleton className="h-32 w-full" />
            </div>
          ) : moduleForbidden ? (
            <p className="text-sm text-muted-foreground">
              Раздел не входит в текущий тариф. Откройте «Тариф и оплата» и выберите тариф с расширенными
              модулями: 3D-карта, экзаменатор, учебный чат-бот и оборудование.
            </p>
          ) : (
            children
          )}
        </CardContent>
      </Card>
    </div>
  )
}