import { Link, Outlet, useLocation } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { useCurrentUser } from '@/features/admin/hooks/use-current-user'
import { ThemeToggle } from '@/features/theme'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Separator } from '@/shared/ui/separator'

const NAV_ITEMS = [
  { label: 'Обзор', to: ROUTES.admin },
  { label: 'Заявки', to: ROUTES.adminLeads },
  { label: 'Журнал аудита', to: ROUTES.adminAuditLog },
  { label: 'Чек-лист М01', to: ROUTES.adminChecklist },
  { label: 'Редакции справочников', to: ROUTES.adminReferenceEditions },
  { label: 'Импорт справочников', to: ROUTES.adminReferenceImports },
  { label: 'Мероприятия СФР', to: ROUTES.adminSfrActivities },
  { label: 'Уровни риска', to: ROUTES.adminRiskLevels },
] as const

export function AdminShell() {
  const location = useLocation()
  const { data: user } = useCurrentUser()

  const roleBadge = user?.is_superuser
    ? 'Администратор: можно менять данные'
    : 'Оператор: только просмотр'

  return (
    <div className="flex min-h-svh flex-col">
      <header className="flex h-14 shrink-0 items-center gap-3 border-b px-4">
        <span className="text-sm font-semibold">Панель оператора</span>
        <Separator orientation="vertical" className="h-6" />
        <nav className="flex flex-1 flex-wrap items-center gap-1">
          {NAV_ITEMS.map((item) => {
            const active =
              item.to === ROUTES.admin
                ? location.pathname === ROUTES.admin
                : location.pathname.startsWith(item.to)
            return (
              <Button
                key={item.to}
                type="button"
                variant={active ? 'secondary' : 'ghost'}
                size="sm"
                asChild
              >
                <Link to={item.to}>{item.label}</Link>
              </Button>
            )
          })}
        </nav>
        <div className="flex items-center gap-2">
          {user ? <Badge variant="outline">{roleBadge}</Badge> : null}
          <Button type="button" variant="ghost" size="sm" asChild>
            <Link to={ROUTES.profilePrivacy}>Профиль и ПДн</Link>
          </Button>
          <ThemeToggle />
        </div>
      </header>
      <main className="flex flex-1 flex-col p-4 md:p-6">
        <Outlet />
      </main>
    </div>
  )
}