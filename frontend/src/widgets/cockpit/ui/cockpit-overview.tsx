import {
  type CockpitSummary,
  cockpitIndexScaleHint,
  cockpitWeightsNote,
  formatCockpitGlobalIndex,
} from '@/entities/cockpit'
import { DirectionScoreCard } from '@/features/cockpit'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

type CockpitOverviewPageProps = {
  summary: CockpitSummary
}

export function CockpitOverviewPage({ summary }: CockpitOverviewPageProps) {
  const indexText = formatCockpitGlobalIndex(summary.global_index, summary.directions)
  const numericIndex =
    indexText === 'Нет данных' ? null : Number.parseInt(indexText, 10)

  return (
    <div className="flex flex-col gap-4">
      <Card>
        <CardHeader>
          <CardTitle>Общий индекс</CardTitle>
          <CardDescription>
            Сводка по направлениям. {cockpitWeightsNote(summary.weights_note)}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-col gap-1">
          <span className="text-4xl font-semibold tabular-nums">{indexText}</span>
          {numericIndex != null ? (
            <span className="text-sm text-muted-foreground">
              {cockpitIndexScaleHint(numericIndex)}
            </span>
          ) : null}
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {Object.entries(summary.directions ?? {}).map(([code, direction]) => (
          <DirectionScoreCard key={code} code={code} direction={direction} />
        ))}
      </div>
    </div>
  )
}