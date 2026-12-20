import { createContext, useContext, type ReactNode } from 'react'

import { useCookieConsent } from '@/features/cookie-consent/hooks/use-cookie-consent'
import type { CookieConsentChoice } from '@/features/cookie-consent/lib/storage'
import { CookieConsentBanner } from '@/features/cookie-consent/ui/cookie-consent-banner'

type CookieConsentContextValue = {
  choice: CookieConsentChoice | null
  bannerOpen: boolean
  acceptEssential: () => void
  acceptAll: () => void
  reopenBanner: () => void
  resetConsent: () => void
}

const CookieConsentContext = createContext<CookieConsentContextValue | null>(null)

export function CookieConsentProvider({ children }: { children: ReactNode }) {
  const consent = useCookieConsent()
  return (
    <CookieConsentContext.Provider value={consent}>
      {children}
      <CookieConsentBanner
        open={consent.bannerOpen}
        onEssential={consent.acceptEssential}
        onAll={consent.acceptAll}
      />
    </CookieConsentContext.Provider>
  )
}

export function useCookieConsentContext() {
  const value = useContext(CookieConsentContext)
  if (!value) {
    throw new Error('useCookieConsentContext must be used within CookieConsentProvider')
  }
  return value
}