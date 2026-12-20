import { MenuIcon } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Button } from '@/shared/ui/button'
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from '@/shared/ui/sheet'
import { ThemeToggle } from '@/widgets/public-layout/ui/theme-toggle'

const navLinks = [
  { href: '/#tariffs', label: 'Тарифы' },
  { href: '/#special', label: 'Спецтариф' },
  { href: '/#modules', label: 'Разделы' },
  { href: '/#faq', label: 'Вопросы' },
  { href: '/#contact', label: 'Связаться' },
] as const

function NavItems({ onNavigate, stacked = false }: { onNavigate?: () => void; stacked?: boolean }) {
  const itemClass =
    'rounded-md px-3 py-2.5 text-sm text-muted-foreground transition-colors hover:bg-muted hover:text-foreground'

  return (
    <nav className={stacked ? 'flex flex-col gap-1' : 'flex items-center gap-1'}>
      {navLinks.map((item) => (
        <a key={item.href} href={item.href} className={itemClass} onClick={onNavigate}>
          {item.label}
        </a>
      ))}
      <Link to={ROUTES.billing} className={itemClass} onClick={onNavigate}>
        Все тарифы
      </Link>
    </nav>
  )
}

export function PublicHeader() {
  const [open, setOpen] = useState(false)

  return (
    <header className="sticky top-0 z-30 border-b border-border/80 bg-background/80 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 md:px-8">
        <Link to={ROUTES.home} className="mr-auto flex min-w-0 items-center gap-2.5 font-semibold tracking-tight">
          <span className="flex size-10 items-center justify-center rounded-lg bg-primary text-sm text-primary-foreground">
            ОТ
          </span>
          <span className="hidden truncate sm:inline">Платформа охраны труда</span>
        </Link>

        <div className="lg:hidden">
          <ThemeToggle />
        </div>

        <Button asChild variant="ghost" size="sm" className="hidden sm:inline-flex lg:hidden">
          <Link to={ROUTES.authLogin}>Вход</Link>
        </Button>
        <Button asChild size="sm" className="hidden sm:inline-flex lg:hidden">
          <Link to={ROUTES.authRegister}>Регистрация</Link>
        </Button>

        <Sheet open={open} onOpenChange={setOpen}>
          <SheetTrigger asChild>
            <Button type="button" variant="outline" size="icon" className="lg:hidden" aria-label="Меню">
              <MenuIcon />
            </Button>
          </SheetTrigger>
          <SheetContent side="right" className="flex flex-col gap-4">
            <SheetHeader>
              <SheetTitle>Навигация</SheetTitle>
            </SheetHeader>
            <NavItems stacked onNavigate={() => setOpen(false)} />
            <div className="mt-auto flex flex-col gap-2 border-t border-border pt-4">
              <Button asChild variant="outline">
                <Link to={ROUTES.authLogin} onClick={() => setOpen(false)}>
                  Вход
                </Link>
              </Button>
              <Button asChild>
                <Link to={ROUTES.authRegister} onClick={() => setOpen(false)}>
                  Регистрация
                </Link>
              </Button>
            </div>
          </SheetContent>
        </Sheet>
      </div>
    </header>
  )
}
