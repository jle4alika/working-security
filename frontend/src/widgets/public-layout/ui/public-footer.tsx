import { Link } from 'react-router-dom'

import { useCookieConsentContext } from '@/features/cookie-consent'
import { ROUTES } from '@/shared/config/routes'
import { MODULE_DEFINITIONS } from '@/shared/config/modules'
import { Separator } from '@/shared/ui/separator'

const serviceLinks = [
  { label: 'Тарифы', to: ROUTES.billing },
  { label: 'Вход', to: ROUTES.authLogin },
  { label: 'Регистрация', to: ROUTES.authRegister },
] as const

const linkClass = 'text-muted-foreground transition-colors hover:text-foreground'

export function PublicFooter() {
  const { reopenBanner } = useCookieConsentContext()
  const featuredModules = MODULE_DEFINITIONS

  return (
    <footer className="border-t border-border bg-card/80">
      <div className="mx-auto flex max-w-7xl flex-col gap-10 px-4 py-14 md:px-8">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          <div className="flex flex-col gap-3">
            <p className="text-sm font-semibold tracking-tight">О сервисе</p>
            <p className="text-sm leading-relaxed text-muted-foreground">
              Единая цифровая среда специалиста по охране труда: аудит, документы, обучение и контроль
              рисков в одной подписке.
            </p>
          </div>
          <div className="flex flex-col gap-3 lg:col-span-2">
            <p className="text-sm font-semibold tracking-tight">Разделы</p>
            <ul className="grid gap-2 text-sm sm:grid-cols-2">
              {featuredModules.map((mod) => (
                <li key={mod.code}>
                  <Link to={ROUTES.feature(mod.slug)} className={linkClass}>
                    {mod.title}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div className="flex flex-col gap-3">
            <p className="text-sm font-semibold tracking-tight">Сервис</p>
            <ul className="flex flex-col gap-2 text-sm">
              {serviceLinks.map((item) => (
                <li key={item.to}>
                  <Link to={item.to} className={linkClass}>
                    {item.label}
                  </Link>
                </li>
              ))}
              <li>
                <Link to={ROUTES.legal} className={linkClass}>
                  Документы
                </Link>
              </li>
              <li>
                <Link to={ROUTES.documentForms} className={linkClass}>
                  Каталог форм
                </Link>
              </li>
              <li>
                <button type="button" className={`${linkClass} text-left`} onClick={reopenBanner}>
                  Настройки cookie
                </button>
              </li>
            </ul>
          </div>
          <div className="flex flex-col gap-3">
            <p className="text-sm font-semibold tracking-tight">Документы и контакты</p>
            <ul className="flex flex-col gap-2 text-sm">
              <li>
                <Link to={ROUTES.legal} className={linkClass}>
                  Юридические документы
                </Link>
              </li>
              <li>
                <Link to={ROUTES.documentForms} className={linkClass}>
                  Каталог форм
                </Link>
              </li>
            </ul>
            <p className="text-sm leading-relaxed text-muted-foreground">
              Тексты политики и адрес поддержки публикуются после согласования с заказчиком. Реквизиты продавца
              на витрине не указаны.
            </p>
          </div>
        </div>
        <Separator />
        <p className="text-center text-[13px] text-muted-foreground">
          © {new Date().getFullYear()} Платформа охраны труда. Реквизиты продавца предоставляет заказчик.
        </p>
      </div>
    </footer>
  )
}
