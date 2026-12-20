import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Button } from '@/shared/ui/button'

type CookieConsentBannerProps = {
  open: boolean
  onEssential: () => void
  onAll: () => void
}

export function CookieConsentBanner({ open, onEssential, onAll }: CookieConsentBannerProps) {
  if (!open) return null

  return (
    <div
      className="border-border bg-card/95 supports-backdrop-filter:bg-card/80 fixed inset-x-0 bottom-0 z-50 border-t p-4 shadow-lg backdrop-blur sm:inset-x-4 sm:bottom-4 sm:max-w-xl sm:rounded-xl sm:border"
      role="dialog"
      aria-labelledby="cookie-consent-title"
      aria-describedby="cookie-consent-desc"
      id="cookie-consent"
    >
      <div className="mx-auto flex max-w-3xl flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div className="flex flex-col gap-1">
          <p id="cookie-consent-title" className="text-sm font-semibold">
            Файлы cookie
          </p>
          <p id="cookie-consent-desc" className="text-muted-foreground text-sm leading-relaxed">
            Необходимые cookie обеспечивают вход и работу интерфейса. Аналитика на публичных страницах
            подключается только после согласия «Принять все».{' '}
            <Link to={ROUTES.legal} className="text-primary hover:underline">
              Политика cookie
            </Link>
            .
          </p>
        </div>
        <div className="flex shrink-0 flex-col gap-2 sm:flex-row">
          <Button type="button" variant="outline" size="sm" onClick={onEssential}>
            Только необходимые
          </Button>
          <Button type="button" size="sm" onClick={onAll}>
            Принять все
          </Button>
        </div>
      </div>
    </div>
  )
}