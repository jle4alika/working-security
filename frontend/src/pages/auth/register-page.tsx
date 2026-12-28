import { useState } from 'react'
import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { useRegister } from '@/features/auth'
import { Button } from '@/shared/ui/button'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Checkbox } from '@/shared/ui/checkbox'
import { Field, FieldDescription, FieldGroup, FieldLabel, FieldSet, FieldLegend } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { AuthLayout, authControlClassName, authSubmitClassName } from '@/widgets/auth/ui/auth-layout'

export function RegisterPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [username, setUsername] = useState('')
  const [policyOk, setPolicyOk] = useState(false)
  const [offerOk, setOfferOk] = useState(false)

  const register = useRegister({
    email,
    password,
    fullName,
    jobTitle,
    username,
    policyOk,
    offerOk,
  })

  const registerError = register.error ?? null

  return (
    <AuthLayout
      title="Регистрация"
      description="Учётная запись специалиста: как к вам обращаться, почта и пароль"
    >
      <form
        className="flex flex-col gap-6"
        onSubmit={(event) => {
          event.preventDefault()
          register.mutate()
        }}
      >
        <FieldGroup className="gap-5">
          <Field>
            <FieldLabel htmlFor="reg-full-name" className="text-base">
              ФИО
            </FieldLabel>
            <Input
              id="reg-full-name"
              autoComplete="name"
              required
              placeholder="Иванов Иван Иванович"
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              className={authControlClassName}
            />
          </Field>
          <Field>
            <FieldLabel htmlFor="reg-job" className="text-base">
              Должность
            </FieldLabel>
            <Input
              id="reg-job"
              autoComplete="organization-title"
              placeholder="Специалист по охране труда"
              value={jobTitle}
              onChange={(event) => setJobTitle(event.target.value)}
              className={authControlClassName}
            />
          </Field>
          <Field>
            <FieldLabel htmlFor="reg-email" className="text-base">
              Электронная почта
            </FieldLabel>
            <Input
              id="reg-email"
              type="email"
              autoComplete="email"
              required
              placeholder="name@company.ru"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              className={authControlClassName}
            />
          </Field>
          <Field>
            <FieldLabel htmlFor="reg-username" className="text-base">
              Логин
            </FieldLabel>
            <Input
              id="reg-username"
              autoComplete="username"
              minLength={3}
              maxLength={32}
              placeholder="Если пусто — соберём из почты"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              className={authControlClassName}
            />
            <FieldDescription>Необязательно. От 3 до 32 символов, если заполняете сами.</FieldDescription>
          </Field>
          <Field>
            <FieldLabel htmlFor="reg-password" className="text-base">
              Пароль
            </FieldLabel>
            <Input
              id="reg-password"
              type="password"
              autoComplete="new-password"
              required
              minLength={8}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className={authControlClassName}
            />
            <FieldDescription>Не менее 8 символов и не только цифры</FieldDescription>
          </Field>
          <FieldSet className="gap-4 rounded-xl border border-border bg-muted/40 p-4 sm:p-5">
            <FieldLegend>Согласия</FieldLegend>
            <Field orientation="horizontal" className="items-start gap-3">
              <Checkbox
                id="consent-policy"
                className="mt-0.5 size-5"
                checked={policyOk}
                onCheckedChange={(v) => setPolicyOk(v === true)}
              />
              <FieldLabel htmlFor="consent-policy" className="text-base leading-snug font-normal">
                Принимаю политику обработки персональных данных
              </FieldLabel>
            </Field>
            <Field orientation="horizontal" className="items-start gap-3">
              <Checkbox
                id="consent-offer"
                className="mt-0.5 size-5"
                checked={offerOk}
                onCheckedChange={(v) => setOfferOk(v === true)}
              />
              <FieldLabel htmlFor="consent-offer" className="text-base leading-snug font-normal">
                Принимаю публичную оферту
              </FieldLabel>
            </Field>
            <FieldDescription>
              Тексты документов — на странице{' '}
              <Link to={ROUTES.legal}>юридических материалов</Link>.
            </FieldDescription>
          </FieldSet>
          {registerError ? (
            <FieldDescription className="text-base text-destructive">
              <UserFacingError
                error={registerError}
                fallback="Не удалось зарегистрироваться. Проверьте поля и повторите."
              />
            </FieldDescription>
          ) : null}
        </FieldGroup>
        <Button
          type="submit"
          size="lg"
          className={authSubmitClassName}
          disabled={register.isPending || !policyOk || !offerOk}
        >
          {register.isPending ? 'Создание…' : 'Зарегистрироваться'}
        </Button>
        <p className="text-base text-muted-foreground">
          Уже есть аккаунт?{' '}
          <Link
            to={ROUTES.authLogin}
            className="font-medium text-primary underline-offset-4 hover:underline"
          >
            Войти
          </Link>
        </p>
      </form>
    </AuthLayout>
  )
}
