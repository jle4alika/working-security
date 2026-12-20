import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { SectionHeading, vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'

const steps = [
  {
    index: '01',
    title: '1. Регистрация',
    text: 'Создайте аккаунт специалиста, примите юридические согласия и подтвердите контакт.',
  },
  {
    index: '02',
    title: '2. Пробный период',
    text: 'Активируйте 14 дней trial, выберите модуль и добавьте первую организацию.',
  },
  {
    index: '03',
    title: '3. Подписка',
    text: 'Оформите тариф, оплатите подписку и откройте полный набор модулей для организаций.',
  },
] as const

export function ConnectionStepsSection() {
  return (
    <section className={vitrinaSectionClass}>
      <SectionHeading
        eyebrow="Старт"
        title="Три шага подключения"
        description="От регистрации до рабочего кабинета — без лишних звонков менеджеру."
      />
      <ol className="grid gap-4 md:grid-cols-3">
        {steps.map((step) => (
          <li key={step.title}>
            <Card className="h-full shadow-elevated transition-transform duration-200 motion-safe:hover:-translate-y-0.5">
              <CardHeader className="gap-3">
                <span className="flex size-10 items-center justify-center rounded-lg bg-primary/10 text-sm font-semibold text-primary">
                  {step.index}
                </span>
                <CardTitle>{step.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm leading-relaxed text-muted-foreground">{step.text}</p>
              </CardContent>
            </Card>
          </li>
        ))}
      </ol>
    </section>
  )
}
