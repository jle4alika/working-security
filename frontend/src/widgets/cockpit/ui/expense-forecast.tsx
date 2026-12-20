import type { CockpitRadar } from '@/entities/cockpit'
import { cockpitEmptyReasonLabel } from '@/entities/cockpit'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'

type ExpenseForecastChartProps = {
  expenseForecast?: CockpitRadar['expense_forecast'] | null
}

export function ExpenseForecastChart({ expenseForecast }: ExpenseForecastChartProps) {
  const isEmpty = !expenseForecast || expenseForecast.status === 'no_data'

  return (
    <Card>
      <CardHeader>
        <CardTitle>Прогноз расходов</CardTitle>
        <CardDescription>Оценка затрат по направлениям ОТ</CardDescription>
      </CardHeader>
      <CardContent>
        {isEmpty ? (
          <p className="text-sm text-muted-foreground">
            {cockpitEmptyReasonLabel(expenseForecast?.empty_reason)}
          </p>
        ) : (
          <p className="text-sm text-muted-foreground">
            Прогноз получен. Суммы по мероприятиям смотрите в разделе «План мероприятий и бюджет».
          </p>
        )}
      </CardContent>
    </Card>
  )
}