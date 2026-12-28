import { ApiError } from '@/shared/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { ModulePageSkeleton } from '@/shared/ui/module-page-skeleton'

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
    return <ModulePageSkeleton variant="dashboard" />
  }

  if (error && !moduleForbidden(error)) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Не удалось загрузить раздел</AlertTitle>
        <AlertDescription>
          <UserFacingError
            error={error}
            fallback="Проверьте соединение и обновите страницу. Если доступ закрыт тарифом, откройте «Тариф и оплата»."
          />
        </AlertDescription>
      </Alert>
    )
  }

  return <>{children}</>
}