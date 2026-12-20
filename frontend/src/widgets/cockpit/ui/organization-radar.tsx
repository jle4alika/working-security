import {
  type CockpitRadar,
  cockpitIndexScaleHint,
  cockpitTaskKindLabel,
  formatCockpitGlobalIndex,
} from '@/entities/cockpit'
import { DirectionScoreCard } from '@/features/cockpit'
import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

type OrganizationRadarViewProps = {
  radar: CockpitRadar
}

export function OrganizationRadarView({ radar }: OrganizationRadarViewProps) {
  const indexText = formatCockpitGlobalIndex(radar.global_index, radar.directions)
  const numericIndex =
    indexText === 'Нет данных' ? null : Number.parseInt(indexText, 10)

  return (
    <div className="flex flex-col gap-4">
      <Card>
        <CardHeader>
          <CardTitle>Сводка по организации</CardTitle>
          <CardDescription>Индекс выбранной организации по направлениям охраны труда</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-2">
          <span className="text-3xl font-semibold tabular-nums">{indexText}</span>
          {numericIndex != null ? (
            <span className="text-sm text-muted-foreground">
              {cockpitIndexScaleHint(numericIndex)}
            </span>
          ) : null}
        </CardContent>
      </Card>

      <div className="grid gap-3 md:grid-cols-2">
        {Object.entries(radar.directions ?? {}).map(([code, direction]) => (
          <DirectionScoreCard key={code} code={code} direction={direction} />
        ))}
      </div>

      {(radar.problems ?? []).length > 0 ? (
        <Card>
          <CardHeader>
            <CardTitle>Проблемы</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            {(radar.problems ?? []).map((problem) => (
              <div key={problem.kind} className="flex items-center justify-between gap-2 text-sm">
                <span>{cockpitTaskKindLabel(problem.kind)}</span>
                <Badge variant={problem.severity === 'high' ? 'destructive' : 'secondary'}>
                  {problem.count}
                </Badge>
              </div>
            ))}
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Проблемы</CardTitle>
            <CardDescription>
              Замечаний нет. Когда появятся просрочки, они соберутся в этом списке.
            </CardDescription>
          </CardHeader>
        </Card>
      )}
    </div>
  )
}