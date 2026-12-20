import { useParams } from 'react-router-dom'

import { FeatureDetail } from '@/widgets/public-feature/ui/feature-detail'

export function FeaturePage() {
  const { code } = useParams<{ code: string }>()
  return <FeatureDetail routeParam={code} />
}