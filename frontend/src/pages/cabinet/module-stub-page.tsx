import { lazy, Suspense, useMemo, type ComponentType } from 'react'
import { useOutletContext, useParams } from 'react-router-dom'

import { isSubscriptionBlocked, type SubscriptionMe } from '@/entities/subscription'
import { parseModuleSegment } from '@/shared/config/module-routes'
import { ROUTES } from '@/shared/config/routes'
import { getModuleByCode, type ModuleCode } from '@/shared/config/modules'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { ModulePageSkeleton } from '@/shared/ui/module-page-skeleton'
import { SubscriptionBanner } from '@/shared/ui/subscription-banner'

const M18Plant3dPage = lazy(() =>
  import('@/pages/cabinet/m18-plant3d-page').then((mod) => ({ default: mod.M18Plant3dPage })),
)
const M19ExamsPage = lazy(() =>
  import('@/pages/cabinet/m19-exams-page').then((mod) => ({ default: mod.M19ExamsPage })),
)
const M20ChatbotPage = lazy(() =>
  import('@/pages/cabinet/m20-chatbot-page').then((mod) => ({ default: mod.M20ChatbotPage })),
)
const M21EquipmentPage = lazy(() =>
  import('@/pages/cabinet/m21-equipment-page').then((mod) => ({ default: mod.M21EquipmentPage })),
)

type CabinetOutletContext = {
  subscription?: SubscriptionMe
  orgId: string
}

type ModulePageProps = {
  orgId: string
  subscription?: SubscriptionMe
}

const MODULE_PAGES: Partial<Record<ModuleCode, ComponentType<ModulePageProps>>> = {
  M18: M18Plant3dPage,
  M19: M19ExamsPage,
  M20: M20ChatbotPage,
  M21: M21EquipmentPage,
}

export function ModuleStubPage() {
  const { moduleSegment, orgId: orgIdParam } = useParams<{
    moduleSegment: string
    orgId: string
  }>()
  const context = useOutletContext<CabinetOutletContext | undefined>()
  const orgId = orgIdParam ?? context?.orgId ?? ''

  const module = useMemo(() => {
    if (!moduleSegment) return undefined
    const code = parseModuleSegment(moduleSegment)
    return code ? getModuleByCode(code) : undefined
  }, [moduleSegment])

  if (!module) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Такого раздела нет</CardTitle>
          <CardDescription>
            Вернитесь в меню кабинета и выберите модуль из списка.
          </CardDescription>
        </CardHeader>
      </Card>
    )
  }

  const ImplementedPage = MODULE_PAGES[module.code]
  if (ImplementedPage) {
    return (
      <Suspense fallback={<ModulePageSkeleton variant="page" />}>
        <ImplementedPage orgId={orgId} subscription={context?.subscription} />
      </Suspense>
    )
  }

  return (
    <div className="flex flex-col gap-4">
      <SubscriptionBanner
        billingHref={ROUTES.cabinetBilling(orgId)}
        blocked={
          context?.subscription
            ? isSubscriptionBlocked(context.subscription.status, context.subscription.trial_active)
            : false
        }
      />
      <Card>
        <CardHeader>
          <CardTitle>
            {module.code} — {module.title}
          </CardTitle>
          <CardDescription>
            Раздел «{module.title}» в кабинете ещё не открыт. Выберите другой модуль в меню слева.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Если раздел нужен для работы, проверьте тариф: часть модулей подключается отдельно.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
