import { Link } from 'react-router-dom'
import type { ReactNode } from 'react'

import { ROUTES } from '@/shared/config/routes'
import {
  isModuleSubscriptionDenied,
  queryErrorMessage,
} from '@/features/module-screen/lib/module-access'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'

type ModuleScreenStateProps = {
  orgId: string
  title: string
  isLoading?: boolean
  isError?: boolean
  error?: unknown
  isEmpty?: boolean
  emptyTitle?: string
  emptyDescription?: string
  emptyAction?: ReactNode
  children?: ReactNode
}

export function ModuleScreenState({
  orgId,
  title,
  isLoading,
  isError,
  error,
  isEmpty,
  emptyTitle = 'Пока нет записей',
  emptyDescription = 'Создайте первую запись, чтобы начать работу.',
  emptyAction,
  children,
}: ModuleScreenStateProps) {
  if (isLoading) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    )
  }

  if (isError && error) {
    const moduleDenied = isModuleSubscriptionDenied(error)
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <Alert variant="destructive">
          <AlertTitle>{moduleDenied ? 'Модуль недоступен' : 'Раздел не открылся'}</AlertTitle>
          <AlertDescription className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <span>{queryErrorMessage(error)}</span>
            {moduleDenied ? (
              <Button variant="secondary" size="sm" asChild>
                <Link to={ROUTES.cabinetBilling(orgId)}>Перейти к оплате</Link>
              </Button>
            ) : null}
          </AlertDescription>
        </Alert>
      </div>
    )
  }

  if (isEmpty) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <Card>
          <CardHeader>
            <CardTitle>{emptyTitle}</CardTitle>
            <CardDescription>{emptyDescription}</CardDescription>
          </CardHeader>
          {emptyAction ? <CardContent>{emptyAction}</CardContent> : null}
        </Card>
      </div>
    )
  }

  return <div className="flex flex-col gap-4">{children}</div>
}