import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { useLogin } from '@/features/auth'
import { ApiError } from '@/shared/api/client'
import { Button } from '@/shared/ui/button'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { AuthLayout, authControlClassName, authSubmitClassName } from '@/widgets/auth/ui/auth-layout'

export function LoginPage() {
  const location = useLocation()
  const from = (location.state as { from?: string } | null)?.from ?? ROUTES.cabinetStart

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const login = useLogin({ email, password, from })

  const errorMessage =
    login.error instanceof ApiError ? login.error.message : login.error ? 'Не удалось войти' : null

  return (
    <AuthLayout title="Вход" description="Почта или имя для входа и пароль от кабинета специалиста">
      <form
        className="flex flex-col gap-6"
        onSubmit={(event) => {
          event.preventDefault()
          login.mutate()
        }}
      >
        <FieldGroup className="gap-5">
          <Field data-invalid={Boolean(errorMessage)}>
            <FieldLabel htmlFor="login-email" className="text-base">
              Почта или имя для входа
            </FieldLabel>
            <Input
              id="login-email"
              type="text"
              autoComplete="username"
              inputMode="email"
              required
              placeholder="name@company.ru или ivanov"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              aria-invalid={Boolean(errorMessage)}
              className={authControlClassName}
            />
          </Field>
          <Field>
            <FieldLabel htmlFor="login-password" className="text-base">
              Пароль
            </FieldLabel>
            <Input
              id="login-password"
              type="password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className={authControlClassName}
            />
          </Field>
          {errorMessage ? (
            <FieldDescription className="text-base text-destructive">{errorMessage}</FieldDescription>
          ) : null}
        </FieldGroup>
        <Button type="submit" size="lg" className={authSubmitClassName} disabled={login.isPending}>
          {login.isPending ? 'Вход…' : 'Войти'}
        </Button>
        <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
          <Link
            to={ROUTES.authForgotPassword}
            className="inline-flex min-h-11 items-center text-base font-medium text-primary underline-offset-4 hover:underline"
          >
            Забыли пароль?
          </Link>
          <Link
            to={ROUTES.authRegister}
            className="inline-flex min-h-11 items-center text-base font-medium text-primary underline-offset-4 hover:underline"
          >
            Регистрация
          </Link>
        </div>
      </form>
    </AuthLayout>
  )
}
