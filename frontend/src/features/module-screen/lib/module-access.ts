import { ApiError } from '@/shared/api/client'
import { readableError } from '@/shared/lib/ru-labels'

export function isModuleSubscriptionDenied(error: unknown): boolean {
  return (
    error instanceof ApiError &&
    error.status === 403 &&
    error.message.includes('Модуль недоступен')
  )
}

export function queryErrorMessage(error: unknown): string {
  return readableError(
    error,
    'Не удалось загрузить данные. Обновите страницу. Если раздел закрыт тарифом, перейдите к оплате.',
  )
}