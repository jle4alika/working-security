import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'

export function AdminAccessDenied() {
  return (
    <div className="flex min-h-svh flex-col items-center justify-center gap-4 p-6">
      <Alert className="max-w-lg">
        <AlertTitle>Нет доступа к панели оператора</AlertTitle>
        <AlertDescription>
          Раздел доступен сотрудникам оператора (чтение) или администраторам с правом записи. Если вам
          нужен доступ — обратитесь к администратору платформы.
        </AlertDescription>
      </Alert>
      <Button type="button" variant="outline" asChild>
        <Link to={ROUTES.cabinetStart}>В кабинет</Link>
      </Button>
    </div>
  )
}