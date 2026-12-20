import { useAdminAccessProbe } from '@/features/admin/hooks/use-admin-access'
import { AdminAccessDenied } from '@/features/admin/ui/admin-access-denied'
import { ApiError } from '@/shared/api/client'
import { Skeleton } from '@/shared/ui/skeleton'
import { AdminShell } from '@/widgets/admin-shell/ui/admin-shell'

export function AdminLayout() {
  const accessProbe = useAdminAccessProbe()

  if (accessProbe.isLoading) {
    return (
      <div className="flex min-h-svh flex-col gap-4 p-6">
        <Skeleton className="h-10 w-full max-w-2xl" />
        <Skeleton className="h-64 w-full" />
      </div>
    )
  }

  if (accessProbe.error instanceof ApiError && accessProbe.error.status === 403) {
    return <AdminAccessDenied />
  }

  if (accessProbe.isError) {
    return (
      <div className="flex min-h-svh items-center justify-center p-6 text-center text-muted-foreground">
        Не удалось открыть панель оператора. Проверьте соединение и обновите страницу.
      </div>
    )
  }

  return <AdminShell />
}