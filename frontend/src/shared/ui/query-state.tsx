import type { ReactNode } from 'react'

import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { EmptyStateCard } from '@/shared/ui/visual-states'
import { Skeleton } from '@/shared/ui/skeleton'

type QueryStateProps = {
  isLoading: boolean
  error: unknown
  isEmpty?: boolean
  emptyTitle?: string
  emptyDescription?: string
  emptyAction?: ReactNode
  skeleton?: ReactNode
  children: ReactNode
}

export function QueryState({
  isLoading,
  error,
  isEmpty = false,
  emptyTitle = 'Нет данных',
  emptyDescription,
  emptyAction,
  skeleton,
  children,
}: QueryStateProps) {
  if (isLoading) {
    return (
      skeleton ?? (
        <div className="flex flex-col gap-2">
          <Skeleton className="h-8 w-full max-w-md" />
          <Skeleton className="h-32 w-full" />
        </div>
      )
    )
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Не удалось загрузить данные</AlertTitle>
        <AlertDescription>
          <UserFacingError
            error={error}
            fallback="Проверьте соединение и обновите страницу. Если запись должна быть, откройте раздел ещё раз из меню кабинета."
          />
        </AlertDescription>
      </Alert>
    )
  }

  if (isEmpty) {
    return (
      <EmptyStateCard title={emptyTitle} description={emptyDescription} action={emptyAction} />
    )
  }

  return <>{children}</>
}