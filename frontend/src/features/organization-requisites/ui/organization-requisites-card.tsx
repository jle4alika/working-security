import { useEffect, useState } from 'react'

import type { OrganizationDetails } from '@/entities/organization'
import { UserFacingError } from '@/shared/ui/user-facing-error'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Field, FieldGroup, FieldLabel } from '@/shared/ui/form'
import { Input } from '@/shared/ui/input'

import { useOrganizationRequisites } from '../hooks/use-organization-requisites'

const DETAIL_FIELDS: { key: keyof OrganizationDetails; label: string; id: string }[] = [
  { key: 'inn', label: 'ИНН', id: 'org-inn' },
  { key: 'kpp', label: 'КПП', id: 'org-kpp' },
  { key: 'ogrn', label: 'ОГРН', id: 'org-ogrn' },
  { key: 'legal_address', label: 'Юридический адрес', id: 'org-legal-address' },
  { key: 'actual_address', label: 'Фактический адрес', id: 'org-actual-address' },
  { key: 'phone', label: 'Телефон', id: 'org-phone' },
  { key: 'email', label: 'Эл. почта', id: 'org-email' },
  { key: 'director_full_name', label: 'Руководитель', id: 'org-director' },
  { key: 'director_position', label: 'Должность руководителя', id: 'org-director-position' },
  { key: 'bank_name', label: 'Банк', id: 'org-bank' },
  { key: 'bank_bik', label: 'БИК', id: 'org-bik' },
  { key: 'checking_account', label: 'Расчётный счёт', id: 'org-checking' },
  { key: 'correspondent_account', label: 'Корреспондентский счёт', id: 'org-correspondent' },
]

function textValue(details: OrganizationDetails | undefined, key: keyof OrganizationDetails): string {
  const value = details?.[key]
  return typeof value === 'string' ? value : ''
}

function emptyToNull(value: string): string | null {
  const trimmed = value.trim()
  return trimmed ? trimmed : null
}

export function OrganizationRequisitesCard({ orgId }: { orgId: string }) {
  const { organizationQuery, save } = useOrganizationRequisites(orgId)
  const [name, setName] = useState('')
  const [details, setDetails] = useState<Record<string, string>>({})
  const [hydratedId, setHydratedId] = useState<string | null>(null)

  useEffect(() => {
    const org = organizationQuery.data
    if (!org || hydratedId === org.id) return
    setName(org.name)
    const next: Record<string, string> = {}
    for (const field of DETAIL_FIELDS) {
      next[field.key] = textValue(org.details, field.key)
    }
    setDetails(next)
    setHydratedId(org.id)
  }, [hydratedId, organizationQuery.data])

  if (organizationQuery.isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Реквизиты организации</CardTitle>
          <CardDescription>Загружаем карточку…</CardDescription>
        </CardHeader>
      </Card>
    )
  }

  if (organizationQuery.isError) {
    return (
      <Alert variant="destructive">
        <AlertTitle>Карточка организации не открылась</AlertTitle>
        <AlertDescription>
          <UserFacingError error={organizationQuery.error} fallback="Не удалось загрузить карточку. Повторите позже." />
        </AlertDescription>
      </Alert>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Реквизиты организации</CardTitle>
        <CardDescription>
          Реквизиты организации для документов и отчётов. Пустое поле при сохранении очищает ранее введённое значение.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form
          className="flex flex-col gap-4"
          onSubmit={(event) => {
            event.preventDefault()
            const payload: OrganizationDetails = {}
            for (const field of DETAIL_FIELDS) {
              payload[field.key] = emptyToNull(details[field.key] ?? '')
            }
            save.mutate({ name: name.trim(), details: payload })
          }}
        >
          <FieldGroup className="grid gap-4 md:grid-cols-2">
            <Field className="md:col-span-2">
              <FieldLabel htmlFor="org-name">Название</FieldLabel>
              <Input id="org-name" required value={name} onChange={(event) => setName(event.target.value)} />
            </Field>
            {DETAIL_FIELDS.map((field) => (
              <Field key={field.key}>
                <FieldLabel htmlFor={field.id}>{field.label}</FieldLabel>
                <Input
                  id={field.id}
                  type={field.key === 'email' ? 'email' : 'text'}
                  value={details[field.key] ?? ''}
                  onChange={(event) =>
                    setDetails((current) => ({ ...current, [field.key]: event.target.value }))
                  }
                />
              </Field>
            ))}
          </FieldGroup>
          <Button type="submit" className="w-fit" disabled={!name.trim() || save.isPending}>
            Сохранить реквизиты
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
