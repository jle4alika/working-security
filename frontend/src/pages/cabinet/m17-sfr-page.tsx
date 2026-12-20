import { useParams } from 'react-router-dom'

import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { SfrModulePage } from '@/widgets/sfr-case'

export function M17SfrPage() {
  const { orgId } = useParams<{ orgId: string }>()
  const id = orgId ?? ''

  return (
    <div className="flex flex-col gap-4">
      <ModulePageHeader
        title="Возмещение из СФР"
        description="Кейсы по годам, переносы затрат, расчёт лимита и выгрузка документов"
      />
      <SfrModulePage orgId={id} />
    </div>
  )
}