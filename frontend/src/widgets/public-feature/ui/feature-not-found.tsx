import { Link } from 'react-router-dom'

import { ROUTES } from '@/shared/config/routes'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

export function FeatureNotFound({ slug }: { slug?: string }) {
  return (
    <div className="mx-auto flex w-full max-w-lg flex-col px-4 py-20 md:px-8">
      <Card className="shadow-elevated">
        <CardHeader className="gap-2">
          <p className="text-sm font-medium text-primary">Каталог</p>
          <CardTitle className="text-2xl">Раздел не найден</CardTitle>
          <CardDescription>
            {slug
              ? `Модуль «${slug}» не существует в каталоге или снят с публикации.`
              : 'Укажите корректный адрес раздела из каталога витрины.'}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-3">
          <Button asChild>
            <Link to={ROUTES.billing}>К витрине тарифов</Link>
          </Button>
          <Button asChild variant="outline">
            <Link to={ROUTES.home}>На главную</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}
