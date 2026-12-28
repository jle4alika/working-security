import { Link, useParams } from 'react-router-dom'

import { OrganizationRequisitesCard } from '@/features/organization-requisites'
import { ROUTES } from '@/shared/config/routes'
import { cabinetModulePath } from '@/shared/config/module-routes'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

export function CabinetHomePage() {
  const { orgId } = useParams<{ orgId: string }>()
  if (!orgId) return null

  return (
    <div className="flex flex-col gap-6">
      <OrganizationRequisitesCard orgId={orgId} />
      <Card>
        <CardHeader>
          <CardTitle>Кабинет специалиста</CardTitle>
          <CardDescription>
            Документы и инструкции — в группе «Документы и контроль» (M03 — инструкции по должностям).
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-2">
          <Button asChild variant="secondary">
            <Link to={cabinetModulePath(orgId, 'M03')}>Инструкции (M03)</Link>
          </Button>
          <Button asChild>
            <Link to={cabinetModulePath(orgId, 'M15')}>Открыть пульт (M15)</Link>
          </Button>
          <Button variant="outline" asChild>
            <Link to={ROUTES.cabinetBilling(orgId)}>Тариф и оплата</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  )
}