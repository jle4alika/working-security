import {
  type CockpitDirection,
  cockpitDirectionTitle,
  cockpitEmptyReasonLabel,
  cockpitMetricLabel,
  cockpitIndexScaleHint,
  cockpitStatusLabel,
} from '@/entities/cockpit'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'

type DirectionScoreCardProps = {
  code: string
  direction: CockpitDirection
}

export function DirectionScoreCard({ code, direction }: DirectionScoreCardProps) {
  const valueLabel = direction.value == null ? 'Нет данных' : String(direction.value)
  const hint = direction.value != null ? cockpitIndexScaleHint(direction.value) : ''

  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-base">{cockpitDirectionTitle(code)}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        <div className="flex items-baseline justify-between gap-2">
          <span className="text-2xl font-semibold tabular-nums">{valueLabel}</span>
          <Badge variant="outline">{cockpitStatusLabel(direction.status)}</Badge>
        </div>
        {hint ? <p className="text-sm text-muted-foreground">{hint}</p> : null}
        {direction.value == null && direction.empty_reason ? (
          <p className="text-sm text-muted-foreground">
            {cockpitEmptyReasonLabel(direction.empty_reason)}
          </p>
        ) : null}
        {direction.metrics && Object.keys(direction.metrics).length > 0 ? (
          <dl className="text-sm text-muted-foreground">
            {Object.entries(direction.metrics).map(([key, val]) => (
              <div key={key} className="flex justify-between gap-2">
                <dt>{cockpitMetricLabel(key)}</dt>
                <dd className="tabular-nums">
                  {typeof val === 'number' || typeof val === 'string' ? val : '—'}
                </dd>
              </div>
            ))}
          </dl>
        ) : null}
      </CardContent>
    </Card>
  )
}