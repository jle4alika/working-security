import { Loader2Icon } from 'lucide-react'
import { type FormEvent, useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useSubmitConnectionLead } from '@/features/lead-submit/hooks/use-submit-connection-lead'
import { usePublicBilling } from '@/features/public-billing'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { Field, FieldDescription, FieldGroup, FieldLabel } from '@/shared/ui/field'
import { Input } from '@/shared/ui/input'
import { Textarea } from '@/shared/ui/textarea'
import { vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'

const CONTACT_METHODS = [
  { value: '', label: 'Не указан' },
  { value: 'any', label: 'Любой' },
  { value: 'phone', label: 'Звонок' },
  { value: 'email', label: 'Письмо' },
  { value: 'max', label: 'МАКС' },
  { value: 'telegram', label: 'Телеграм' },
] as const

function isValidEmail(value: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim())
}

export function IndividualContactSection() {
  const mutation = useSubmitConnectionLead()
  const [searchParams] = useSearchParams()
  const tariffFromCard = searchParams.get('tariff')?.trim() ?? ''
  const { data: billing } = usePublicBilling('month')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [orgName, setOrgName] = useState('')
  const [comment, setComment] = useState('')
  const [policyAck, setPolicyAck] = useState(false)
  const [tariffCode, setTariffCode] = useState(tariffFromCard)
  const [contactMethod, setContactMethod] = useState('')
  const [convenientTime, setConvenientTime] = useState('')
  const [orgCount, setOrgCount] = useState('')
  const [emailInvalid, setEmailInvalid] = useState(false)
  const [policyInvalid, setPolicyInvalid] = useState(false)

  useEffect(() => {
    setTariffCode(tariffFromCard)
  }, [tariffFromCard])

  useEffect(() => {
    if (window.location.hash !== '#contact') return
    document.getElementById('contact')?.scrollIntoView({ block: 'start' })
  }, [tariffFromCard])

  const onSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const invalidEmail = !isValidEmail(email)
    const invalidPolicy = !policyAck
    setEmailInvalid(invalidEmail)
    setPolicyInvalid(invalidPolicy)
    if (invalidEmail || invalidPolicy) {
      toast.error('Проверьте электронную почту и согласие на обработку данных')
      return
    }

    const parsedOrgCount = orgCount.trim() ? Number(orgCount) : null
    if (parsedOrgCount != null && (!Number.isInteger(parsedOrgCount) || parsedOrgCount < 1)) {
      toast.error('Число организаций укажите целым числом')
      return
    }

    mutation.mutate(
      {
        contact_email: email.trim(),
        contact_phone: phone.trim(),
        organization_name: orgName.trim(),
        comment: comment.trim(),
        policy_ack: true,
        tariff_preset: tariffCode || null,
        contact_method: contactMethod,
        convenient_time: convenientTime.trim(),
        org_count: parsedOrgCount,
      },
      {
        onSuccess: () => {
          toast.success('Заявка принята — мы свяжемся с вами')
          setEmail('')
          setPhone('')
          setOrgName('')
          setComment('')
          setPolicyAck(false)
          setContactMethod('')
          setConvenientTime('')
          setOrgCount('')
          setTariffCode('')
        },
        onError: (error) => {
          toast.error(error instanceof Error ? error.message : 'Не удалось отправить заявку')
        },
      },
    )
  }

  return (
    <section id="contact" className={`${vitrinaSectionClass} scroll-mt-24`}>
      <Card className="mx-auto w-full max-w-3xl shadow-elevated">
        <CardHeader className="items-center text-center">
          <p className="text-sm font-medium text-primary">Консультация</p>
          <CardTitle className="text-2xl">Индивидуальное обращение</CardTitle>
          <CardDescription>
            Нужна консультация по тарифу или подключению нескольких площадок? Оставьте контакты — менеджер ответит
            в рабочее время.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {mutation.isError ? (
            <Alert variant="destructive" className="mb-4">
              <AlertTitle>Ошибка отправки</AlertTitle>
              <AlertDescription>
                {mutation.error instanceof Error ? mutation.error.message : 'Повторите попытку.'}
              </AlertDescription>
            </Alert>
          ) : null}

          <form onSubmit={onSubmit}>
            <FieldGroup>
              <Field data-invalid={emailInvalid || undefined}>
                <FieldLabel htmlFor="contact-email">Электронная почта</FieldLabel>
                <Input
                  id="contact-email"
                  type="email"
                  autoComplete="email"
                  aria-invalid={emailInvalid}
                  value={email}
                  onChange={(event) => {
                    setEmail(event.target.value)
                    setEmailInvalid(false)
                  }}
                  required
                />
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-phone">Телефон</FieldLabel>
                <Input
                  id="contact-phone"
                  type="tel"
                  autoComplete="tel"
                  value={phone}
                  onChange={(event) => setPhone(event.target.value)}
                />
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-org">Организация</FieldLabel>
                <Input
                  id="contact-org"
                  value={orgName}
                  onChange={(event) => setOrgName(event.target.value)}
                  placeholder="Необязательно"
                />
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-tariff">Тариф</FieldLabel>
                <select
                  id="contact-tariff"
                  className="border-input bg-background h-10 rounded-lg border px-3 text-sm"
                  value={tariffCode}
                  onChange={(event) => setTariffCode(event.target.value)}
                >
                  <option value="">Без тарифа</option>
                  {(billing?.tariffs ?? []).map((tariff) => (
                    <option key={tariff.code} value={tariff.code}>
                      {tariff.name}
                    </option>
                  ))}
                  {tariffCode && !(billing?.tariffs ?? []).some((tariff) => tariff.code === tariffCode) ? (
                    <option value={tariffCode}>{tariffCode}</option>
                  ) : null}
                </select>
                <FieldDescription>
                  С карточки тарифа поле уже заполнено. Пустое значение — заявка без тарифа.
                </FieldDescription>
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-method">Способ связи</FieldLabel>
                <select
                  id="contact-method"
                  className="border-input bg-background h-10 rounded-lg border px-3 text-sm"
                  value={contactMethod}
                  onChange={(event) => setContactMethod(event.target.value)}
                >
                  {CONTACT_METHODS.map((method) => (
                    <option key={method.value || 'empty'} value={method.value}>
                      {method.label}
                    </option>
                  ))}
                </select>
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-time">Удобное время</FieldLabel>
                <Input
                  id="contact-time"
                  value={convenientTime}
                  onChange={(event) => setConvenientTime(event.target.value)}
                />
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-org-count">Число организаций</FieldLabel>
                <Input
                  id="contact-org-count"
                  inputMode="numeric"
                  value={orgCount}
                  onChange={(event) => setOrgCount(event.target.value)}
                />
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-comment">Комментарий</FieldLabel>
                <Textarea
                  id="contact-comment"
                  value={comment}
                  onChange={(event) => setComment(event.target.value)}
                  rows={4}
                  placeholder="Опишите задачу или выбранный тариф"
                />
              </Field>

              <Field data-invalid={policyInvalid || undefined} orientation="horizontal">
                <Checkbox
                  id="contact-policy"
                  checked={policyAck}
                  aria-invalid={policyInvalid}
                  onCheckedChange={(checked) => {
                    setPolicyAck(checked === true)
                    setPolicyInvalid(false)
                  }}
                />
                <FieldLabel htmlFor="contact-policy" className="font-normal">
                  Согласен на обработку персональных данных
                </FieldLabel>
              </Field>
              {policyInvalid ? (
                <FieldDescription className="text-destructive">Необходимо согласие</FieldDescription>
              ) : null}

              <Button type="submit" disabled={mutation.isPending} className="w-full">
                {mutation.isPending ? <Loader2Icon className="animate-spin" data-icon="inline-start" /> : null}
                Отправить
              </Button>
            </FieldGroup>
          </form>
        </CardContent>
      </Card>
    </section>
  )
}