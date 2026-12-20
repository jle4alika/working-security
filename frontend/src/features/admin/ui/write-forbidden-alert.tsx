import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'

type WriteForbiddenAlertProps = {
  message?: string
}

export function WriteForbiddenAlert({
  message = 'Менять эти данные может только администратор платформы. Вам доступен просмотр.',
}: WriteForbiddenAlertProps) {
  return (
    <Alert>
      <AlertTitle>Действие недоступно</AlertTitle>
      <AlertDescription>{message}</AlertDescription>
    </Alert>
  )
}