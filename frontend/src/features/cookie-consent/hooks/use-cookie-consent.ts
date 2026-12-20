import { useCallback, useEffect, useState } from 'react'

import { applyAnalyticsConsent } from '@/features/cookie-consent/lib/metrika'
import {
  clearCookieConsent,
  readCookieConsent,
  writeCookieConsent,
  type CookieConsentChoice,
} from '@/features/cookie-consent/lib/storage'

export function useCookieConsent() {
  const [choice, setChoice] = useState<CookieConsentChoice | null>(() => readCookieConsent())
  const [bannerOpen, setBannerOpen] = useState(() => readCookieConsent() === null)

  useEffect(() => {
    applyAnalyticsConsent(choice)
  }, [choice])

  const acceptEssential = useCallback(() => {
    writeCookieConsent('essential')
    setChoice('essential')
    setBannerOpen(false)
  }, [])

  const acceptAll = useCallback(() => {
    writeCookieConsent('all')
    setChoice('all')
    setBannerOpen(false)
    applyAnalyticsConsent('all')
  }, [])

  const reopenBanner = useCallback(() => {
    setBannerOpen(true)
  }, [])

  const resetConsent = useCallback(() => {
    clearCookieConsent()
    setChoice(null)
    setBannerOpen(true)
  }, [])

  return {
    choice,
    bannerOpen,
    acceptEssential,
    acceptAll,
    reopenBanner,
    resetConsent,
  }
}