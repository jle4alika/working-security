import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Skeleton } from '@/shared/ui/skeleton'

type ModuleRequestStateProps = {
  isLoading: boolean
  error: unknown
  children: React.ReactNode
}

export function moduleForbidden(error: unknown): boolean {
  return error instanceof ApiError && error.status === 403
}

export function ModuleRequestState({ isLoading, error, children }: ModuleRequestStateProps) {
  if (isLoading) {
    return (
      <div className="flex flex-col gap-3">
        <Skeleton className="h-10 w-full" />
        <Skeleton className="h-32 w-full" />
        <Skeleton className="h-48 w-full" />
      </div>
    )
  }

  if (error && !moduleForbidden(error)) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Не удалось загрузить раздел</AlertTitle>
        <AlertDescription>
          {readableError(error, 'Проверьте соединение и обновите страницу. Если доступ закрыт тарифом, откройте «Тариф и оплата».')}
        </AlertDescription>
      </Alert>
    )
  }

  return <>{children}</>
}