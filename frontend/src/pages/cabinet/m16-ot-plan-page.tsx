import { useParams } from 'react-router-dom'

import { ModulePageHeader } from '@/shared/ui/module-page-header'
import { OtPlanModulePage } from '@/widgets/ot-plan'

export function M16OtPlanPage() {
  const { orgId } = useParams<{ orgId: string }>()
  const id = orgId ?? ''

  return (
    <div className="flex flex-col gap-4">
      <ModulePageHeader
        title="План мероприятий и бюджет"
        description="Годовой план, сбор из модулей, бюджет и сравнение с 0,2% ФОТ"
      />
      <OtPlanModulePage orgId={id} />
    </div>
  )
}