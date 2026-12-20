import { usePublicBilling } from '@/features/public-billing'
import { Alert, AlertDescription, AlertTitle } from '@/shared/ui/alert'
import { MotionAccordion } from '@/shared/ui/motion-accordion'
import { Skeleton } from '@/shared/ui/skeleton'
import { SectionHeading, vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'
import { cn } from '@/shared/lib/utils'

export function FaqSection() {
  const { data, isLoading, isError } = usePublicBilling('month')
  const faqItems = data?.faq ?? []

  return (
    <section id="faq" className={cn(vitrinaSectionClass, 'scroll-mt-24')}>
      <SectionHeading
        align="center"
        eyebrow="Поддержка"
        title="Частые вопросы"
        description="Короткие ответы о тарифах, пробном периоде и работе кабинета."
        className="max-w-xl"
      />

      <div className="mx-auto flex w-full max-w-3xl flex-col gap-4">
        {isLoading ? (
          <div className="flex flex-col gap-2">
            {Array.from({ length: 4 }).map((_, index) => (
              <Skeleton key={index} className="h-14 w-full rounded-xl" />
            ))}
          </div>
        ) : null}

        {isError ? (
          <Alert>
            <AlertTitle>Свежие ответы сейчас не загрузились</AlertTitle>
            <AlertDescription>Обновите страницу, чтобы снова запросить ответы с сервера.</AlertDescription>
          </Alert>
        ) : null}

        {!isLoading && !isError && faqItems.length === 0 ? (
          <p className="text-center text-sm text-muted-foreground">Пока нет опубликованных вопросов.</p>
        ) : null}

        {!isLoading && !isError && faqItems.length > 0 ? (
          <MotionAccordion
            items={faqItems.map((item, index) => ({
              value: `faq-${index}`,
              trigger: item.question,
              content: (
                <div
                  className="faq-answer text-sm leading-relaxed text-muted-foreground"
                  dangerouslySetInnerHTML={{ __html: item.answer_html }}
                />
              ),
            }))}
          />
        ) : null}
      </div>
    </section>
  )
}
