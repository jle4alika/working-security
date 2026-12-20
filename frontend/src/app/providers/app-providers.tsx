import type { PropsWithChildren } from 'react'
import { BrowserRouter } from 'react-router-dom'

import { CookieConsentProvider } from '@/app/providers/cookie-consent-provider'
import { MotionProvider } from '@/app/providers/motion-provider'
import { QueryProvider } from '@/app/providers/query-provider'
import { SessionExpiredRedirect } from '@/app/providers/session-expired-redirect'
import { ThemeProvider } from '@/app/providers/theme-provider'
import { Toaster } from '@/shared/ui/sonner'
import { TooltipProvider } from '@/shared/ui/tooltip'

export function AppProviders({ children }: PropsWithChildren) {
  return (
    <ThemeProvider>
      <MotionProvider>
        <QueryProvider>
          <TooltipProvider>
            <BrowserRouter>
              <CookieConsentProvider>
                <SessionExpiredRedirect />
                {children}
                <Toaster richColors closeButton position="top-right" />
              </CookieConsentProvider>
            </BrowserRouter>
          </TooltipProvider>
        </QueryProvider>
      </MotionProvider>
    </ThemeProvider>
  )
}