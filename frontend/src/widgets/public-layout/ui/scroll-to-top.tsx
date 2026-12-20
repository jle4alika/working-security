import { ArrowUpIcon } from 'lucide-react'
import { useEffect, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/lib/utils'

export function ScrollToTop({ className }: { className?: string }) {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > 480)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <Button
      type="button"
      size="icon"
      className={cn(
        'fixed right-4 bottom-4 z-40 shadow-elevated transition-opacity md:bottom-6',
        className,
        visible ? 'opacity-100' : 'pointer-events-none opacity-0',
      )}
      aria-label="Наверх"
      onClick={() => {
        const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
        window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' })
      }}
    >
      <ArrowUpIcon />
    </Button>
  )
}