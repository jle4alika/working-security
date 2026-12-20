import { useParams } from 'react-router-dom'

import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { CockpitModulePage } from '@/widgets/cockpit'

export function M15CockpitPage() {
  const { orgId } = useParams<{ orgId: string }>()
  const id = orgId ?? ''

  return (
    <div className="flex flex-col gap-4">
      <ModulePageHeader
        title="Пульт специалиста"
        description="Сводка по направлениям, очередь дел, радар организации и лента за 90 дней"
      />
      <CockpitModulePage orgId={id} />
    </div>
  )
}