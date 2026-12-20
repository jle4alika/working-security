import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

const SECTIONS = [
  {
    title: 'Заявки на подключение и спецтариф',
    description: 'Очередь заявок с витрины и спецкатегории. Смена статуса — только суперпользователь.',
    to: ROUTES.adminLeads,
  },
  {
    title: 'Журнал аудита',
    description: 'Действия в админке: фильтры по пользователю и типу операции, постранично.',
    to: ROUTES.adminAuditLog,
  },
  {
    title: 'Чек-лист аудита (М01)',
    description: 'Справочник пунктов: создание, импорт JSON/CSV, штрафы и удаление — суперпользователь.',
    to: ROUTES.adminChecklist,
  },
  {
    title: 'Редакции справочников',
    description: 'Версии нормативных редакций, привязка к публикации на prod.',
    to: ROUTES.adminReferenceEditions,
  },
  {
    title: 'Импорт справочников',
    description: 'Validate, apply и статус job. Apply не пишет в целевые таблицы (`committed_to_target: false`).',
    to: ROUTES.adminReferenceImports,
  },
  {
    title: 'Мероприятия СФР (М17)',
    description: 'Справочник 347н/497н. Создание, правка и удаление записей — суперпользователь.',
    to: ROUTES.adminSfrActivities,
  },
  {
    title: 'Границы уровней риска (М10)',
    description: 'Пороги балла, которые сервер уже использует в картах риска.',
    to: ROUTES.adminRiskLevels,
  },
] as const

export function AdminHomePage() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Панель администратора оператора</h1>
        <p className="text-muted-foreground mt-1 max-w-2xl text-sm">
          Операции, влияющие на клиентский опыт: заявки, справочники и журнал изменений. Панель не
          входит в кабинет специалиста по охране труда.
        </p>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {SECTIONS.map((section) => (
          <Card key={section.to}>
            <CardHeader>
              <CardTitle className="text-base">
                <Link to={section.to} className="hover:underline">
                  {section.title}
                </Link>
              </CardTitle>
              <CardDescription>{section.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <Link to={section.to} className="text-primary text-sm font-medium hover:underline">
                Перейти →
              </Link>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}