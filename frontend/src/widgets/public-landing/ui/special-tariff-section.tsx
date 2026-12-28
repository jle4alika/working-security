import { Loader2Icon } from 'lucide-react'
import { type FormEvent, useState } from 'react'
import { toast } from 'sonner'

import { useSubmitSpecialTariffLead } from '@/features/lead-submit/hooks/use-submit-special-tariff-lead'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import {
  Field,
  FieldDescription,
  FieldGroup,
  FieldLabel,
} from '@/shared/ui/field'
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

const BASIS_OPTIONS = [
  { value: 'club', label: 'Партнёрский клуб' },
  { value: 'education', label: 'Образовательная организация' },
  { value: 'nonprofit', label: 'Некоммерческая организация' },
  { value: 'other', label: 'Другое основание' },
] as const

function isValidEmail(value: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim())
}

export function SpecialTariffSection() {
  const mutation = useSubmitSpecialTariffLead()
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [basisType, setBasisType] = useState<string>(BASIS_OPTIONS[0].value)
  const [basisRef, setBasisRef] = useState('')
  const [comment, setComment] = useState('')
  const [policyAck, setPolicyAck] = useState(false)
  const [emailInvalid, setEmailInvalid] = useState(false)
  const [policyInvalid, setPolicyInvalid] = useState(false)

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

    mutation.mutate(
      {
        contact_email: email.trim(),
        contact_phone: phone.trim(),
        basis_type: basisType,
        basis_reference: basisRef.trim(),
        comment: comment.trim(),
        policy_ack: true,
      },
      {
        onSuccess: () => {
          toast.success('Заявка на спецтариф отправлена')
          setEmail('')
          setPhone('')
          setBasisRef('')
          setComment('')
          setPolicyAck(false)
        },
        onError: (error) => {
          toast.error(error instanceof Error ? error.message : 'Не удалось отправить заявку')
        },
      },
    )
  }

  return (
    <section id="special" className={`${vitrinaSectionClass} scroll-mt-24`}>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)]">
        <Card className="h-fit shadow-elevated">
          <CardHeader>
            <p className="text-sm font-medium text-primary">Льгота</p>
            <CardTitle className="text-2xl">Специальный тариф</CardTitle>
            <CardDescription>
              Для партнёров, учебных центров и проектов с основанием на льготу. Менеджер согласует условия после
              заявки.
            </CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-muted-foreground">
            Укажите тип основания и контакты. Мы не публикуем фиксированную цену в этом блоке — расчёт
            индивидуальный.
          </CardContent>
        </Card>

        <Card className="shadow-elevated">
          <CardHeader>
            <CardTitle className="text-lg">Заявка на спецтариф</CardTitle>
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
                  <FieldLabel htmlFor="special-email">Электронная почта</FieldLabel>
                  <Input
                    id="special-email"
                    type="email"
                    autoComplete="email"
                    value={email}
                    aria-invalid={emailInvalid}
                    onChange={(event) => {
                      setEmail(event.target.value)
                      setEmailInvalid(false)
                    }}
                    placeholder="name@company.ru"
                    required
                  />
                </Field>

                <Field>
                  <FieldLabel htmlFor="special-phone">Телефон</FieldLabel>
                  <Input
                    id="special-phone"
                    type="tel"
                    autoComplete="tel"
                    value={phone}
                    onChange={(event) => setPhone(event.target.value)}
                    placeholder="+7 …"
                  />
                </Field>

                <Field>
                  <FieldLabel htmlFor="basis-type">Тип основания</FieldLabel>
                  <Select value={basisType} onValueChange={setBasisType}>
                    <SelectTrigger id="basis-type" className="w-full">
                      <SelectValue placeholder="Выберите тип" />
                    </SelectTrigger>
                    <SelectContent>
                      {BASIS_OPTIONS.map((option) => (
                        <SelectItem key={option.value} value={option.value}>
                          {option.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </Field>

                <Field>
                  <FieldLabel htmlFor="basis-ref">Документ / реквизит основания</FieldLabel>
                  <Input
                    id="basis-ref"
                    value={basisRef}
                    onChange={(event) => setBasisRef(event.target.value)}
                    placeholder="Номер договора, сертификат…"
                  />
                </Field>

                <Field>
                  <FieldLabel htmlFor="special-comment">Комментарий</FieldLabel>
                  <Textarea
                    id="special-comment"
                    value={comment}
                    onChange={(event) => setComment(event.target.value)}
                    placeholder="Опишите организацию и желаемый объём"
                    rows={3}
                  />
                </Field>

                <Field data-invalid={policyInvalid || undefined} orientation="horizontal">
                  <Checkbox
                    id="special-policy"
                    checked={policyAck}
                    aria-invalid={policyInvalid}
                    onCheckedChange={(checked) => {
                      setPolicyAck(checked === true)
                      setPolicyInvalid(false)
                    }}
                  />
                  <FieldLabel htmlFor="special-policy" className="font-normal">
                    Согласен на обработку персональных данных
                  </FieldLabel>
                </Field>
                {policyInvalid ? (
                  <FieldDescription className="text-destructive">Необходимо согласие</FieldDescription>
                ) : null}

                <Button type="submit" disabled={mutation.isPending} className="w-full sm:w-auto">
                  {mutation.isPending ? <Loader2Icon className="animate-spin" data-icon="inline-start" /> : null}
                  Отправить заявку
                </Button>
              </FieldGroup>
            </form>
          </CardContent>
        </Card>
      </div>
    </section>
  )
}