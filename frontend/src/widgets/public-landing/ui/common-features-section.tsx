import { CheckIcon } from 'lucide-react'

import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { vitrinaSectionClass } from '@/widgets/public-landing/ui/section-heading'

const items = [
  'Единый кабинет специалиста и руководителя',
  'Контроль сроков и напоминания по ключевым процессам',
  'Импорт кадров и выгрузки для отчётности',
  'Разграничение доступа по организациям',
  'Масштабирование от одной площадки до группы компаний',
] as const

export function CommonFeaturesSection() {
  return (
    <section className={vitrinaSectionClass}>
      <Card className="shadow-elevated">
        <CardHeader>
          <p className="text-sm font-medium text-primary">На всех тарифах</p>
          <CardTitle className="text-2xl">Общие возможности платформы</CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="grid gap-3 sm:grid-cols-2">
            {items.map((text) => (
              <li key={text} className="flex items-start gap-3 rounded-lg bg-muted/60 px-3 py-3 text-sm">
                <span className="mt-0.5 flex size-5 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground [&_svg]:size-3">
                  <CheckIcon />
                </span>
                <span className="leading-relaxed text-foreground">{text}</span>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </section>
  )
}
