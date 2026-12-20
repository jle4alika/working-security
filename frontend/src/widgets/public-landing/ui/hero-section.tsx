import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'

const trialPoints = [
  '14 дней без карты на этапе регистрации',
  'Один модуль на выбор плюс пульт и обучение',
  'Документы Word и Excel из шаблонов',
] as const

export function HeroSection() {
  return (
    <section className="mx-auto grid w-full max-w-7xl items-center gap-10 px-4 py-16 md:px-8 md:py-24 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,0.85fr)] lg:gap-16">
      <div className="flex flex-col gap-6">
        <Badge variant="secondary" className="w-fit">
          21 модуль в одной подписке
        </Badge>
        <div className="flex flex-col gap-4">
          <h1 className="max-w-xl text-4xl font-semibold tracking-tight md:text-5xl md:leading-[1.08]">
            Витрина для специалиста по охране труда
          </h1>
          <p className="max-w-xl text-base leading-relaxed text-muted-foreground md:text-lg">
            Аудит, документы Word и Excel, обучение и контроль рисков — без разрозненных таблиц. Выберите тариф,
            начните пробный период 14 дней и подключите организацию за несколько шагов.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Button asChild size="lg">
            <a href="#tariffs">Смотреть тарифы</a>
          </Button>
          <Button asChild variant="outline" size="lg">
            <Link to={ROUTES.authRegister}>Начать бесплатно</Link>
          </Button>
        </div>
      </div>

      <Card className="shadow-elevated">
        <CardHeader className="gap-2">
          <p className="text-sm font-medium text-primary">Пробный доступ</p>
          <CardTitle className="text-2xl">14 дней, чтобы проверить рабочий контур</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col gap-5">
          <p className="text-sm leading-relaxed text-muted-foreground">
            14 дней, один модуль на выбор, пульт и обучение по правилам trial — без карты на этапе регистрации.
          </p>
          <ul className="flex flex-col gap-2">
            {trialPoints.map((point) => (
              <li key={point} className="flex items-start gap-2 text-sm text-foreground">
                <span className="mt-1.5 size-1.5 shrink-0 rounded-full bg-primary" aria-hidden />
                <span>{point}</span>
              </li>
            ))}
          </ul>
          <Button asChild className="w-full">
            <Link to={ROUTES.authRegister}>Зарегистрироваться</Link>
          </Button>
        </CardContent>
      </Card>
    </section>
  )
}
