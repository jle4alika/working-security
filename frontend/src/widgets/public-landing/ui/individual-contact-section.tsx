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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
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
                <Select
                  value={tariffCode || '__none__'}
                  onValueChange={(next) => setTariffCode(next === '__none__' ? '' : next)}
                >
                  <SelectTrigger id="contact-tariff" className="w-full">
                    <SelectValue placeholder="Без тарифа" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="__none__">Без тарифа</SelectItem>
                    {(billing?.tariffs ?? []).map((tariff) => (
                      <SelectItem key={tariff.code} value={tariff.code}>
                        {tariff.name}
                      </SelectItem>
                    ))}
                    {tariffCode && !(billing?.tariffs ?? []).some((tariff) => tariff.code === tariffCode) ? (
                      <SelectItem value={tariffCode}>{tariffCode}</SelectItem>
                    ) : null}
                  </SelectContent>
                </Select>
                <FieldDescription>
                  С карточки тарифа поле уже заполнено. Пустое значение — заявка без тарифа.
                </FieldDescription>
              </Field>

              <Field>
                <FieldLabel htmlFor="contact-method">Способ связи</FieldLabel>
                <Select
                  value={contactMethod || '__unset__'}
                  onValueChange={(next) => setContactMethod(next === '__unset__' ? '' : next)}
                >
                  <SelectTrigger id="contact-method" className="w-full">
                    <SelectValue placeholder="Не указан" />
                  </SelectTrigger>
                  <SelectContent>
                    {CONTACT_METHODS.map((method) => (
                      <SelectItem
                        key={method.value || '__unset__'}
                        value={method.value || '__unset__'}
                      >
                        {method.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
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