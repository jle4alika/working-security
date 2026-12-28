import type { ReactNode } from 'react'

import { cn } from '@/shared/lib/utils'

type SidebarPanelProps = {
  children: ReactNode
  className?: string
  variant?: 'default' | 'extended'
}

export function SidebarPanel({ children, className, variant = 'default' }: SidebarPanelProps) {
  return (
    <div
      className={cn(
        'rounded-xl border p-1.5 shadow-sm',
        'border-sidebar-border/90 bg-background/75 dark:bg-background/12',
        'group-data-[collapsible=icon]:rounded-md group-data-[collapsible=icon]:border-0',
        'group-data-[collapsible=icon]:bg-transparent group-data-[collapsible=icon]:p-0',
        'group-data-[collapsible=icon]:shadow-none',
        variant === 'extended' &&
          'border-extended/30 bg-extended/8 dark:border-extended/25 dark:bg-extended/10',
        className,
      )}
    >
      {children}
    </div>
  )
}