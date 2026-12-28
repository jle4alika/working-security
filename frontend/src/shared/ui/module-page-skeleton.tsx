import { cn } from '@/shared/lib/utils'
import { Card, CardContent, CardHeader } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'

type ModulePageSkeletonProps = {
  title?: string
  variant?: 'page' | 'table' | 'dashboard'
  className?: string
}

export function ModulePageSkeleton({
  title,
  variant = 'page',
  className,
}: ModulePageSkeletonProps) {
  return (
    <div
      role="status"
      aria-live="polite"
      aria-busy="true"
      className={cn('flex flex-col gap-5', className)}
    >
      <span className="sr-only">{title ? `Загрузка: ${title}` : 'Загрузка данных'}</span>
      <div className="flex flex-col gap-2">
        <Skeleton className="h-9 w-full max-w-md" />
        <Skeleton className="h-4 w-full max-w-xl" />
      </div>

      {variant === 'dashboard' ? (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 3 }).map((_, index) => (
            <Card key={index} className="border-border/80 shadow-sm">
              <CardHeader className="gap-3">
                <Skeleton className="h-5 w-32" />
                <Skeleton className="h-8 w-20" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-24 w-full rounded-lg" />
              </CardContent>
            </Card>
          ))}
        </div>
      ) : null}

      <Card className="border-border/80 shadow-sm">
        <CardHeader className="flex flex-row items-center justify-between gap-4">
          <Skeleton className="h-6 w-40" />
          {variant !== 'table' ? <Skeleton className="h-9 w-28 rounded-lg" /> : null}
        </CardHeader>
        <CardContent className="flex flex-col gap-3">
          {variant === 'table'
            ? Array.from({ length: 6 }).map((_, index) => (
                <div
                  key={index}
                  className="grid grid-cols-[6rem_1fr_5rem] gap-3 border-b border-border/60 pb-3 last:border-0"
                >
                  <Skeleton className="h-5 w-full" />
                  <Skeleton className="h-5 w-full" />
                  <Skeleton className="h-8 w-full rounded-md" />
                </div>
              ))
            : Array.from({ length: 4 }).map((_, index) => (
                <Skeleton key={index} className="h-12 w-full rounded-lg" />
              ))}
        </CardContent>
      </Card>
    </div>
  )
}