import { useState } from 'react'
import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { useForgotPassword } from '@/features/auth'
import { ApiError } from '@/shared/api/client'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { AuthLayout, authControlClassName, authSubmitClassName } from '@/widgets/auth/ui/auth-layout'

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [sent, setSent] = useState(false)

  const forgot = useForgotPassword(email, () => setSent(true))

  const errorMessage =
    forgot.error instanceof ApiError ? forgot.error.message : forgot.error ? 'Ошибка запроса' : null

  return (
    <AuthLayout
      title="Восстановление пароля"
      description="Укажите почту учётной записи — отправим ссылку для нового пароля"
    >
      {sent ? (
        <Alert>
          <AlertTitle>Запрос принят</AlertTitle>
          <AlertDescription>
            Если адрес зарегистрирован, на него придёт письмо с инструкцией по сбросу пароля.
          </AlertDescription>
        </Alert>
      ) : (
        <form
          className="flex flex-col gap-6"
          onSubmit={(event) => {
            event.preventDefault()
            forgot.mutate()
          }}
        >
          <FieldGroup className="gap-5">
            <Field>
              <FieldLabel htmlFor="forgot-email" className="text-base">
                Электронная почта
              </FieldLabel>
              <Input
                id="forgot-email"
                type="email"
                autoComplete="email"
                required
                placeholder="name@company.ru"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className={authControlClassName}
              />
            </Field>
            {errorMessage ? (
              <FieldDescription className="text-base text-destructive">{errorMessage}</FieldDescription>
            ) : null}
          </FieldGroup>
          <Button type="submit" size="lg" className={authSubmitClassName} disabled={forgot.isPending}>
            {forgot.isPending ? 'Отправка…' : 'Отправить ссылку'}
          </Button>
        </form>
      )}
      <p className="mt-6 text-base text-muted-foreground">
        <Link
          to={ROUTES.authLogin}
          className="inline-flex min-h-11 items-center font-medium text-primary underline-offset-4 hover:underline"
        >
          Вернуться ко входу
        </Link>
      </p>
    </AuthLayout>
  )
}
