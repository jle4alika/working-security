import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LuCircleHelp,
  LuCreditCard,
  LuHouse,
  LuLayoutGrid,
  LuLogIn,
  LuMail,
  LuPin,
  LuSparkles,
  LuUserPlus,
} from 'react-icons/lu'

import { getAccessToken } from '@/shared/api/client'
import { ROUTES } from '@/shared/config/routes'
import { cn } from '@/shared/lib/utils'
import { Button } from '@/shared/ui/button'
import { ThemeToggle } from '@/widgets/public-layout/ui/theme-toggle'

const PIN_KEY = 'ws_public_nav_pinned'

const sectionLinks = [
  { href: '/#tariffs', label: 'Тарифы', icon: LuCreditCard },
  { href: '/#special', label: 'Спецтариф', icon: LuSparkles },
  { href: '/#modules', label: 'Разделы', icon: LuLayoutGrid },
  { href: '/#faq', label: 'Вопросы', icon: LuCircleHelp },
  { href: '/#contact', label: 'Связаться', icon: LuMail },
] as const

type PublicSideMenuProps = {
  pinned: boolean
  onPinnedChange: (pinned: boolean) => void
}

export function readPublicNavPinned(): boolean {
  try {
    return localStorage.getItem(PIN_KEY) === '1'
  } catch {
    return false
  }
}

export function PublicSideMenu({ pinned, onPinnedChange }: PublicSideMenuProps) {
  const [hovered, setHovered] = useState(false)
  const [signedIn, setSignedIn] = useState(false)
  const expanded = pinned || hovered

  useEffect(() => {
    const sync = () => setSignedIn(Boolean(getAccessToken()))
    sync()
    window.addEventListener('focus', sync)
    return () => window.removeEventListener('focus', sync)
  }, [])

  const itemClass = cn(
    'flex h-10 items-center gap-2.5 rounded-lg text-sm text-muted-foreground transition-colors hover:bg-muted hover:text-foreground',
    expanded ? 'w-full justify-start px-2.5' : 'w-10 justify-center px-0',
  )

  return (
    <aside
      className={cn(
        'fixed top-4 right-3 z-40 hidden max-h-[calc(100svh-2rem)] flex-col items-center gap-2 overflow-y-auto rounded-2xl border border-border bg-card p-2 shadow-elevated lg:flex',
        expanded ? 'w-64' : 'w-16',
        'transition-[width] duration-200 motion-reduce:transition-none',
      )}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      <Link to={ROUTES.home} className={itemClass} title={expanded ? undefined : 'На главную'}>
        <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary text-sm font-semibold text-primary-foreground">
          ОТ
        </span>
        {expanded ? <span className="truncate font-semibold text-foreground">Охрана труда</span> : null}
      </Link>

      <nav className="flex w-full flex-col items-center gap-1" aria-label="Разделы витрины">
        {sectionLinks.map((item) => {
          const Icon = item.icon
          return (
            <a key={item.href} href={item.href} className={itemClass} title={expanded ? undefined : item.label}>
              <Icon className="size-4 shrink-0" aria-hidden />
              {expanded ? <span className="truncate">{item.label}</span> : <span className="sr-only">{item.label}</span>}
            </a>
          )
        })}
      </nav>

      <div className="mt-auto flex w-full flex-col items-center gap-1 border-t border-border pt-2">
        {signedIn ? (
          <Link to={ROUTES.cabinetStart} className={itemClass} title={expanded ? undefined : 'Кабинет'}>
            <LuHouse className="size-4 shrink-0" aria-hidden />
            {expanded ? <span>Кабинет</span> : <span className="sr-only">Кабинет</span>}
          </Link>
        ) : (
          <>
            <Link to={ROUTES.authLogin} className={itemClass} title={expanded ? undefined : 'Вход'}>
              <LuLogIn className="size-4 shrink-0" aria-hidden />
              {expanded ? <span>Вход</span> : <span className="sr-only">Вход</span>}
            </Link>
            <Link to={ROUTES.authRegister} className={itemClass} title={expanded ? undefined : 'Регистрация'}>
              <LuUserPlus className="size-4 shrink-0" aria-hidden />
              {expanded ? <span>Регистрация</span> : <span className="sr-only">Регистрация</span>}
            </Link>
          </>
        )}
        <div className={cn('flex w-full items-center gap-1', expanded ? 'justify-between px-1' : 'flex-col')}>
          <ThemeToggle />
          <Button
            type="button"
            variant={pinned ? 'secondary' : 'ghost'}
            size="icon"
            aria-pressed={pinned}
            aria-label={pinned ? 'Открепить меню' : 'Закрепить меню'}
            title={pinned ? 'Открепить меню' : 'Закрепить меню'}
            onClick={() => onPinnedChange(!pinned)}
          >
            <LuPin className={cn('size-4', pinned && 'text-primary')} aria-hidden />
          </Button>
        </div>
      </div>
    </aside>
  )
}
