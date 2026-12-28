import * as React from 'react'
import { motion, useReducedMotion } from 'framer-motion'
import { cn } from 'cn'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'

type EmptyStateCardProps = React.ComponentProps<typeof Card> & {
  title: string
  description?: string
  action?: React.ReactNode
}

export function EmptyStateCard({ title, description, action, className, ...props }: EmptyStateCardProps) {
  return (
    <Card className={cn('border-dashed shadow-none', className)} {...props}>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        {description ? <CardDescription>{description}</CardDescription> : null}
      </CardHeader>
      {action ? <CardContent>{action}</CardContent> : null}
    </Card>
  )
}

type ListSkeletonCardProps = {
  title?: string
  rows?: number
}

export function ListSkeletonCard({ title, rows = 4 }: ListSkeletonCardProps) {
  return (
    <Card className="border-border/80 shadow-sm" role="status" aria-busy="true" aria-live="polite">
      <span className="sr-only">Загрузка списка{title ? `: ${title}` : ''}</span>
      <CardHeader>
        <Skeleton className="h-6 w-56" />
        {title ? <CardDescription>{title}</CardDescription> : null}
      </CardHeader>
      <CardContent className="flex flex-col gap-3">
        {Array.from({ length: rows }).map((_, index) => (
          <Skeleton key={index} className="h-12 w-full rounded-lg" />
        ))}
      </CardContent>
    </Card>
  )
}

type MotionTableRowProps = React.ComponentProps<typeof motion.tr> & {
  index?: number
}

export function MotionTableRow({ index = 0, className, ...props }: MotionTableRowProps) {
  const shouldReduceMotion = useReducedMotion()

  return (
    <motion.tr
      data-slot="table-row"
      className={cn(
        'border-b transition-colors hover:bg-muted/50 has-aria-expanded:bg-muted/50 data-[state=selected]:bg-muted',
        className,
      )}
      initial={shouldReduceMotion ? false : { opacity: 0, y: 6 }}
      animate={shouldReduceMotion ? undefined : { opacity: 1, y: 0 }}
      transition={
        shouldReduceMotion
          ? undefined
          : { duration: 0.18, ease: 'easeOut', delay: Math.min(index, 8) * 0.02 }
      }
      {...props}
    />
  )
}
