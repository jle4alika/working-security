import { FileSpreadsheetIcon, LayoutGridIcon, ShieldCheckIcon, TimerIcon } from 'lucide-react'

import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'

const stats = [
  {
    title: '21 раздел',
    description: 'Полный каталог задач специалиста ОТ — от аудита до расширенных модулей.',
    icon: LayoutGridIcon,
  },
  {
    title: '14 дней trial',
    description: 'Пробный доступ, чтобы оценить рабочие сценарии до оплаты подписки.',
    icon: TimerIcon,
  },
  {
    title: 'Word и Excel',
    description: 'Выгрузка документов из шаблонов приложения Б прямо из модулей.',
    icon: FileSpreadsheetIcon,
  },
  {
    title: 'Защита данных',
    description: 'Разграничение доступа по организациям и подписке, обработка в соответствии с 152-ФЗ.',
    icon: ShieldCheckIcon,
  },
] as const

export function StatsSection() {
  return (
    <section className="mx-auto w-full max-w-7xl px-4 pb-4 md:px-8">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((item) => (
          <Card
            key={item.title}
            className="shadow-elevated transition-transform duration-200 motion-safe:hover:-translate-y-0.5"
          >
            <CardHeader className="flex flex-row items-center gap-3">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary [&_svg]:size-5">
                <item.icon />
              </span>
              <CardTitle>{item.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-relaxed text-muted-foreground">{item.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </section>
  )
}
