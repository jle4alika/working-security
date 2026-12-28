import { CreditCardIcon, LayoutDashboardIcon, LogOutIcon } from 'lucide-react'
import { Link, Outlet, useLocation, useNavigate, useParams } from 'react-router-dom'
import { useEffect } from 'react'

import { ROUTES } from '@/shared/config/routes'
import { useLogout } from '@/features/auth'
import { useOrganizations } from '@/features/org-context'
import {
  isSubscriptionBlocked,
  subscriptionStatusLabel,
  useSubscriptionMe,
} from '@/features/subscription'
import { ThemeToggle } from '@/features/theme'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { PageTransition } from '@/shared/ui/page-transition'
import { Separator } from '@/shared/ui/separator'
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarTrigger,
} from '@/shared/ui/sidebar'
import { ModuleNav } from '@/widgets/cabinet-shell/ui/module-nav'
import { OrgSwitcher } from '@/widgets/cabinet-shell/ui/org-switcher'
import { SidebarPanel } from '@/widgets/cabinet-shell/ui/sidebar-panel'
import { SubscriptionBanner } from '@/shared/ui/subscription-banner'

export function CabinetShell() {
  const { orgId } = useParams<{ orgId: string }>()
  const location = useLocation()
  const navigate = useNavigate()
  const { data: orgs, isLoading: orgsLoading } = useOrganizations()
  const { data: subscription } = useSubscriptionMe()
  const logout = useLogout()

  useEffect(() => {
    if (orgsLoading || !orgId || !orgs?.length) return
    const exists = orgs.some((o) => o.id === orgId)
    if (!exists) {
      navigate(ROUTES.cabinet(orgs[0].id), { replace: true })
    }
  }, [orgId, orgs, orgsLoading, navigate])

  if (!orgId) {
    return null
  }

  const statusLabel = subscription
    ? subscriptionStatusLabel(subscription.status, subscription.trial_active)
    : '…'
  const homePath = ROUTES.cabinet(orgId)
  const billingPath = ROUTES.cabinetBilling(orgId)

  return (
    <SidebarProvider>
      <Sidebar>
        <SidebarHeader className="gap-3 p-3">
          <SidebarPanel className="flex flex-col gap-3 p-3">
            <Link to={homePath} className="flex items-center gap-2">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-sidebar-primary text-sm font-semibold text-sidebar-primary-foreground">
                ОТ
              </span>
              <span className="truncate text-sm font-semibold tracking-tight group-data-[collapsible=icon]:hidden">
                Рабочая безопасность
              </span>
            </Link>
            <OrgSwitcher />
          </SidebarPanel>
        </SidebarHeader>
        <SidebarContent className="gap-2 pb-2">
          <div className="px-2">
            <SidebarPanel>
              <SidebarMenu className="gap-0.5">
                <SidebarMenuItem>
                  <SidebarMenuButton asChild isActive={location.pathname === homePath}>
                    <Link to={homePath}>
                      <LayoutDashboardIcon />
                      <span>Обзор</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
                <SidebarMenuItem>
                  <SidebarMenuButton asChild isActive={location.pathname === billingPath}>
                    <Link to={billingPath}>
                      <CreditCardIcon />
                      <span>Тариф и оплата</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              </SidebarMenu>
            </SidebarPanel>
          </div>
          <ModuleNav orgId={orgId} />
        </SidebarContent>
        <SidebarFooter className="p-3 pt-0">
          <SidebarPanel className="p-1">
            <Button
              type="button"
              variant="ghost"
              className="w-full justify-start"
              disabled={logout.isPending}
              onClick={() => logout.mutate()}
            >
              <LogOutIcon data-icon="inline-start" />
              {logout.isPending ? 'Выход…' : 'Выйти'}
            </Button>
          </SidebarPanel>
        </SidebarFooter>
      </Sidebar>
      <SidebarInset className="flex min-h-svh flex-col">
        <header className="sticky top-0 z-20 flex h-14 shrink-0 items-center gap-3 border-b bg-background/85 px-4 backdrop-blur-md">
          <SidebarTrigger />
          <Separator orientation="vertical" className="h-6" />
          <p className="hidden text-sm text-muted-foreground sm:block">Кабинет специалиста</p>
          <div className="flex flex-1 items-center justify-end gap-2">
            <Button type="button" variant="ghost" size="sm" asChild>
              <Link to={ROUTES.cabinetProfile(orgId)}>Профиль и ПДн</Link>
            </Button>
            <Badge variant="secondary">{statusLabel}</Badge>
            <ThemeToggle />
          </div>
        </header>
        <SubscriptionBanner
          billingHref={ROUTES.cabinetBilling(orgId)}
          blocked={
            subscription
              ? isSubscriptionBlocked(subscription.status, subscription.trial_active)
              : false
          }
        />
        <div className="flex flex-1 flex-col p-4 md:p-8">
          <PageTransition transitionKey={location.pathname}>
            <Outlet context={{ subscription, orgId }} />
          </PageTransition>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}