import { useEffect, useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'

import { cn } from '@/shared/lib/utils'
import { PageTransition } from '@/shared/ui/page-transition'
import { PublicFooter } from '@/widgets/public-layout/ui/public-footer'
import { PublicHeader } from '@/widgets/public-layout/ui/public-header'
import { PublicSideMenu, readPublicNavPinned } from '@/widgets/public-layout/ui/public-side-menu'
import { ScrollToTop } from '@/widgets/public-layout/ui/scroll-to-top'

export function PublicLayout() {
  const location = useLocation()
  const [pinned, setPinned] = useState(false)

  useEffect(() => {
    setPinned(readPublicNavPinned())
  }, [])

  const setPinnedPersisted = (next: boolean) => {
    setPinned(next)
    try {
      localStorage.setItem('ws_public_nav_pinned', next ? '1' : '0')
    } catch {
      /* закрепление меню не критично для работы витрины */
    }
  }

  return (
    <div className={cn('public-surface flex min-h-svh flex-col', pinned ? 'lg:pr-72' : 'lg:pr-20')}>
      <PublicHeader />
      <PublicSideMenu pinned={pinned} onPinnedChange={setPinnedPersisted} />
      <main className="flex-1">
        <PageTransition transitionKey={location.pathname}>
          <Outlet />
        </PageTransition>
      </main>
      <PublicFooter />
      <ScrollToTop className={pinned ? 'lg:right-80' : 'lg:right-24'} />
    </div>
  )
}
