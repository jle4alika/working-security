import type { CookieConsentChoice } from '@/features/cookie-consent/lib/storage'

declare global {
  interface Window {
    ym?: (counterId: number, method: string, ...args: unknown[]) => void
  }
}

function metrikaCounterId(): number | null {
  const raw = import.meta.env.VITE_YANDEX_METRIKA_ID?.trim()
  if (!raw) return null
  const id = Number.parseInt(raw, 10)
  return Number.isFinite(id) && id > 0 ? id : null
}

let injected = false

/** Подключает счётчик только при согласии «все» и заданном ID (§9.4 product/10). */
export function applyAnalyticsConsent(choice: CookieConsentChoice | null): void {
  const counterId = metrikaCounterId()
  if (!counterId || choice !== 'all') return
  if (injected) return
  injected = true

  const script = document.createElement('script')
  script.async = true
  script.src = `https://mc.yandex.ru/metrika/tag.js`
  script.onload = () => {
    window.ym?.(counterId, 'init', {
      clickmap: true,
      trackLinks: true,
      accurateTrackBounce: true,
    })
  }
  document.head.appendChild(script)
}