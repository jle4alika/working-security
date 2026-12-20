export type CookieConsentChoice = 'essential' | 'all'

const STORAGE_KEY = 'ws_cookie_consent'

export function readCookieConsent(): CookieConsentChoice | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw === 'essential' || raw === 'all') return raw
    return null
  } catch {
    return null
  }
}

export function writeCookieConsent(choice: CookieConsentChoice): void {
  try {
    localStorage.setItem(STORAGE_KEY, choice)
  } catch {
    /* предпочтение cookie не критично для работы приложения */
  }
}

export function clearCookieConsent(): void {
  try {
    localStorage.removeItem(STORAGE_KEY)
  } catch {
    /* см. writeCookieConsent */
  }
}