import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { PageTransition } from '@/shared/ui/page-transition'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

type AuthLayoutProps = {
  title: string
  description?: string
  children: ReactNode
}

const points = [
  '21 раздел в одной подписке',
  '14 дней пробного доступа без карты',
  'Документы Word и Excel из шаблонов',
] as const

/** Общая высота полей на экранах входа: не крошечный h-8 из базового Input. */
export const authControlClassName = 'h-12 px-3.5 text-base md:text-base'

/** Кнопка на всю ширину формы, чтобы её было видно и удобно нажимать. */
export const authSubmitClassName = 'h-12 w-full text-base font-medium'

export function AuthLayout({ title, description, children }: AuthLayoutProps) {
  return (
    <main className="public-surface min-h-svh lg:grid lg:grid-cols-[minmax(0,1fr)_minmax(32rem,44rem)]">
      <aside className="hidden flex-col justify-between gap-12 border-r border-border bg-card/80 px-10 py-12 motion-safe:animate-in motion-safe:fade-in-0 motion-safe:duration-500 lg:flex xl:px-14 xl:py-16">
        <Link to={ROUTES.home} className="flex items-center gap-3 text-lg font-semibold tracking-tight">
          <span className="flex size-11 items-center justify-center rounded-xl bg-primary text-sm text-primary-foreground">
            ОТ
          </span>
          Платформа охраны труда
        </Link>
        <div className="flex max-w-lg flex-col gap-6">
          <p className="text-sm font-medium text-primary">Кабинет специалиста</p>
          <h2 className="text-4xl font-semibold tracking-tight text-balance xl:text-[2.75rem] xl:leading-[1.12]">
            Охрана труда без разрозненных таблиц
          </h2>
          <p className="max-w-md text-base leading-relaxed text-muted-foreground">
            Аудит, сроки обучения и контроль рисков — в одной рабочей среде. Карта на регистрации не нужна.
          </p>
          <ul className="flex flex-col gap-3">
            {points.map((point) => (
              <li key={point} className="flex items-center gap-3 text-base text-foreground">
                <span className="size-2 shrink-0 rounded-full bg-primary" aria-hidden />
                {point}
              </li>
            ))}
          </ul>
        </div>
        <p className="text-sm text-muted-foreground">Тариф выбирается отдельно, после входа в кабинет.</p>
      </aside>

      <div className="flex min-h-svh flex-col px-4 py-8 sm:px-6 sm:py-10 lg:px-8 lg:py-10 xl:px-10">
        <Link
          to={ROUTES.home}
          className="mb-6 flex items-center gap-2.5 text-base font-semibold tracking-tight lg:hidden"
        >
          <span className="flex size-10 items-center justify-center rounded-xl bg-primary text-sm text-primary-foreground">
            ОТ
          </span>
          Платформа охраны труда
        </Link>
        <div className="my-auto w-full min-w-0">
          <PageTransition transitionKey={title}>
            <Card className="w-full border-border bg-card shadow-elevated [--card-spacing:--spacing(6)] sm:[--card-spacing:--spacing(8)]">
              <CardHeader className="gap-2">
                <CardTitle className="text-3xl font-semibold tracking-tight">{title}</CardTitle>
                {description ? (
                  <CardDescription className="text-base leading-relaxed">{description}</CardDescription>
                ) : null}
              </CardHeader>
              <CardContent>{children}</CardContent>
            </Card>
          </PageTransition>
        </div>
      </div>
    </main>
  )
}
