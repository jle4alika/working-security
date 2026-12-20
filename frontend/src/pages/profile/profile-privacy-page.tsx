import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { type DataRequestKind } from '@/entities/privacy'
import { usePrivacyProfile } from '@/features/privacy'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'
import { Textarea } from '@/shared/ui/textarea'

const REQUEST_KINDS: { value: DataRequestKind; label: string }[] = [
  { value: 'access', label: 'Доступ к персональным данным' },
  { value: 'rectification', label: 'Уточнение (исправление) данных' },
  { value: 'erasure', label: 'Удаление данных' },
  { value: 'withdraw_consent', label: 'Отзыв согласия' },
  { value: 'other', label: 'Иное обращение' },
]

export function ProfilePrivacyPage() {
  const [kind, setKind] = useState<DataRequestKind>('access')
  const [email, setEmail] = useState('')
  const [text, setText] = useState('')
  const [mailingOptIn, setMailingOptIn] = useState(true)

  const { userQuery, submitRequest, patchMailing } = usePrivacyProfile({
    kind,
    email,
    text,
    onMailingSaved: setMailingOptIn,
  })

  useEffect(() => {
    if (userQuery.data?.email) {
      setEmail(userQuery.data.email)
    }
  }, [userQuery.data?.email])

  return (
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-8 py-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Профиль и персональные данные</h1>
        <p className="text-muted-foreground mt-1 text-sm">
          Обращения по ПДн и управление согласиями. Ответ оператора — до 10 рабочих дней, кроме
          мгновенного отзыва рассылки.
        </p>
        <p className="mt-2 text-sm">
          <Link to={ROUTES.legal} className="text-primary hover:underline">
            Юридические документы
          </Link>
          {' · '}
          <Link to={ROUTES.admin} className="text-primary hover:underline">
            Панель оператора
          </Link>
        </p>
      </div>

      {userQuery.data ? (
        <Alert>
          <AlertTitle>Учётная запись</AlertTitle>
          <AlertDescription className="flex flex-wrap items-center gap-2">
            <span>{userQuery.data.email}</span>
            {userQuery.data.is_superuser ? <Badge variant="secondary">Администратор платформы</Badge> : null}
          </AlertDescription>
        </Alert>
      ) : null}

      <Card>
        <CardHeader>
          <CardTitle>Согласие на рассылку</CardTitle>
          <CardDescription>
            Снимите галочку — рассылка отключится сразу.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <label className="flex items-center gap-2 text-sm">
            <Checkbox
              checked={mailingOptIn}
              disabled={patchMailing.isPending}
              onCheckedChange={(checked) => {
                const next = checked === true
                patchMailing.mutate(next)
              }}
            />
            Получать информационные письма от оператора
          </label>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Форма обращения</CardTitle>
          <CardDescription>Доступ, исправление, удаление данных или отзыв согласия.</CardDescription>
        </CardHeader>
        <CardContent>
          <form
            className="flex flex-col gap-4"
            onSubmit={(event) => {
              event.preventDefault()
              submitRequest.mutate()
            }}
          >
            <FieldGroup>
              <Field>
                <FieldLabel htmlFor="req-kind">Вид обращения</FieldLabel>
                <select
                  id="req-kind"
                  className="border-input bg-background h-10 w-full rounded-lg border px-3 text-sm"
                  value={kind}
                  onChange={(event) => setKind(event.target.value as DataRequestKind)}
                >
                  {REQUEST_KINDS.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </Field>
              <Field>
                <FieldLabel htmlFor="req-email">Электронная почта для ответа</FieldLabel>
                <Input
                  id="req-email"
                  type="email"
                  required
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                />
              </Field>
              <Field>
                <FieldLabel htmlFor="req-text">Текст обращения</FieldLabel>
                <Textarea
                  id="req-text"
                  rows={4}
                  value={text}
                  onChange={(event) => setText(event.target.value)}
                />
                <FieldDescription>ФИО можно указать в тексте обращения.</FieldDescription>
              </Field>
            </FieldGroup>
            <Button type="submit" className="w-fit" disabled={submitRequest.isPending}>
              Отправить обращение
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}